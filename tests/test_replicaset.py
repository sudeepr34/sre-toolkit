from sre_toolkit.replicaset import (
    check_replicasets,
    replicasets_from_json,
    to_markdown,
    ReplicaSet,
)


def _replicaset(**kwargs) -> ReplicaSet:
    defaults = dict(
        name="api-abc12",
        namespace="prod",
        desired=3,
        available=3,
        ready=3,
        owner="api",
        revision=3,
        latest_revision=3,
    )
    defaults.update(kwargs)
    return ReplicaSet(**defaults)


def test_clean_ok():
    results = check_replicasets([_replicaset()])
    assert results[0].verdict == "ok"
    assert results[0].issues == []


def test_no_available_replicas_blocked():
    results = check_replicasets([_replicaset(available=0, ready=0)])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["no available replicas"]


def test_orphaned_serving_blocked():
    results = check_replicasets([_replicaset(owner="")])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["orphaned, still serving", "no owner"]


def test_degraded_risky():
    results = check_replicasets([_replicaset(available=1, ready=1)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["degraded"]


def test_not_ready_risky():
    results = check_replicasets([_replicaset(ready=1)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["not ready"]


def test_superseded_revision_risky():
    results = check_replicasets([_replicaset(revision=2)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["superseded revision still serving"]


def test_missing_owner_risky():
    results = check_replicasets(
        [_replicaset(owner="", desired=0, available=0, ready=0)]
    )
    assert results[0].verdict == "risky"
    assert results[0].issues == ["no owner"]


def test_scaled_to_zero_ok():
    results = check_replicasets(
        [_replicaset(desired=0, available=0, ready=0)]
    )
    assert results[0].verdict == "ok"
    assert results[0].issues == []


def test_blocked_beats_risky():
    results = check_replicasets(
        [_replicaset(available=0, ready=0, owner="")]
    )
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["no available replicas", "no owner"]


def test_markdown_counts():
    results = check_replicasets(
        [_replicaset(), _replicaset(name="api-dead", available=0, ready=0)]
    )
    report = to_markdown(results)
    assert "- ReplicaSets checked: 2" in report
    assert "- OK: 1" in report
    assert "- Blocked: 1" in report
    assert (
        "| api-dead | prod | 3 | 0 | 0 | api | 3/3 "
        "| blocked | no available replicas |" in report
    )
