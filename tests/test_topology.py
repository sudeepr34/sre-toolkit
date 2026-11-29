from sre_toolkit.topology import (
    check_topology,
    topology_from_json,
    to_markdown,
    Workload,
)


def _workload(**kwargs) -> Workload:
    defaults = dict(
        name="api",
        namespace="prod",
        replicas=3,
        zones=3,
        max_skew=1,
        owner="platform",
    )
    defaults.update(kwargs)
    return Workload(**defaults)


def test_clean_ok():
    results = check_topology([_workload()])
    assert results[0].verdict == "ok"
    assert results[0].issues == []


def test_single_zone_blocked():
    results = check_topology([_workload(zones=1)])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["single-zone deployment"]


def test_single_replica_risky():
    results = check_topology([_workload(replicas=1, zones=1)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["single replica"]


def test_two_zones_risky():
    results = check_topology([_workload(zones=2)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["fewer than 3 zones"]


def test_max_skew_risky():
    results = check_topology([_workload(max_skew=2)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["maxSkew above 1"]


def test_missing_owner_risky():
    results = check_topology([_workload(owner="")])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["no owner"]


def test_blocked_beats_risky():
    results = check_topology([_workload(zones=1, owner="")])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["single-zone deployment", "no owner"]


def test_markdown_counts():
    results = check_topology(
        [_workload(), _workload(name="web", zones=1)]
    )
    report = to_markdown(results)
    assert "- Workloads checked: 2" in report
    assert "- OK: 1" in report
    assert "- Blocked: 1" in report
    assert "| web | prod | 3 | 1 | 1 | platform | blocked | single-zone deployment |" in report


def test_from_json_defaults():
    workloads = topology_from_json([{"name": "api"}])
    assert workloads[0].namespace == "default"
    assert workloads[0].replicas == 1
    assert workloads[0].zones == 1
    assert workloads[0].max_skew == 1
    assert workloads[0].owner == ""
