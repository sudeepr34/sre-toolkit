from sre_toolkit.gateway import (
    check_gateway,
    gateway_from_json,
    to_markdown,
    GatewayRoute,
)


def _route(**kwargs) -> GatewayRoute:
    defaults = dict(
        name="api",
        namespace="prod",
        parent="prod-gw",
        backend="api-svc",
        tls=True,
        hostname="api.example.com",
        owner="platform",
    )
    defaults.update(kwargs)
    return GatewayRoute(**defaults)


def test_clean_ok():
    results = check_gateway([_route()])
    assert results[0].verdict == "ok"
    assert results[0].issues == []


def test_no_parent_blocked():
    results = check_gateway([_route(parent="")])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["no parent gateway"]


def test_no_backend_blocked():
    results = check_gateway([_route(backend="")])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["no backend service"]


def test_no_tls_risky():
    results = check_gateway([_route(tls=False)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["no TLS"]


def test_catch_all_hostname_risky():
    results = check_gateway([_route(hostname="")])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["catch-all hostname"]


def test_missing_owner_risky():
    results = check_gateway([_route(owner="")])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["no owner"]


def test_blocked_beats_risky():
    results = check_gateway([_route(parent="", tls=False, owner="")])
    assert results[0].verdict == "blocked"
    assert results[0].issues == [
        "no parent gateway",
        "no TLS",
        "no owner",
    ]


def test_markdown_counts():
    results = check_gateway([_route(), _route(name="web", parent="")])
    report = to_markdown(results)
    assert "- Routes checked: 2" in report
    assert "- OK: 1" in report
    assert "- Blocked: 1" in report
    assert (
        "| web | prod | — | api-svc | yes | api.example.com | platform "
        "| blocked | no parent gateway |" in report
    )


def test_markdown_empty():
    report = to_markdown([])
    assert "- Routes checked: 0" in report
    assert "No routes to check." in report


def test_from_json_defaults():
    routes = gateway_from_json([{"name": "api"}])
    assert routes[0].namespace == "default"
    assert routes[0].parent == ""
    assert routes[0].backend == ""
    assert routes[0].tls is False
    assert routes[0].hostname == ""
    assert routes[0].owner == ""
