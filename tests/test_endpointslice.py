from sre_toolkit.endpointslice import (
    check_slices,
    slices_from_json,
    to_markdown,
    EndpointSlice,
)


def _slice(**kwargs) -> EndpointSlice:
    defaults = dict(
        name="checkout-abc12",
        service="checkout",
        endpoints=3,
        ready=3,
        orphaned=False,
        owner="platform",
    )
    defaults.update(kwargs)
    return EndpointSlice(**defaults)


def test_clean_ok():
    results = check_slices([_slice()])
    assert results[0].verdict == "ok"
    assert results[0].issues == []


def test_no_endpoints_blocked():
    results = check_slices([_slice(endpoints=0, ready=0)])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["no endpoints"]


def test_no_ready_endpoints_blocked():
    results = check_slices([_slice(endpoints=3, ready=0)])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["no ready endpoints"]


def test_partial_ready_risky():
    results = check_slices([_slice(endpoints=3, ready=1)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["endpoints not ready"]


def test_orphaned_risky():
    results = check_slices([_slice(orphaned=True)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["owning service missing"]


def test_missing_owner_risky():
    results = check_slices([_slice(owner="")])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["no owner"]


def test_blocked_beats_risky():
    results = check_slices(
        [_slice(endpoints=0, ready=0, orphaned=True, owner="")]
    )
    assert results[0].verdict == "blocked"
    assert results[0].issues == [
        "no endpoints",
        "owning service missing",
        "no owner",
    ]


def test_ready_boundary_ok():
    results = check_slices([_slice(endpoints=3, ready=3)])
    assert results[0].verdict == "ok"
    assert results[0].issues == []


def test_from_json_defaults():
    slices = slices_from_json([{"name": "bare-xyz98"}])
    assert slices[0].service == ""
    assert slices[0].endpoints == 1
    assert slices[0].ready == 1
    assert slices[0].orphaned is False
    assert slices[0].owner == ""


def test_markdown_counts():
    results = check_slices(
        [_slice(), _slice(name="empty-xyz98", endpoints=0, ready=0)]
    )
    out = to_markdown(results)
    assert "Slices checked: 2" in out
    assert "- OK: 1" in out
    assert "- Blocked: 1" in out
    assert "| empty-xyz98 | checkout | 0 | 0 | no | platform " in out
