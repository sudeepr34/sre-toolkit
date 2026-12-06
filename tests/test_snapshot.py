from sre_toolkit.snapshot import (
    check_snapshots,
    snapshots_from_json,
    to_markdown,
    VolumeSnapshot,
)


def _snapshot(**kwargs) -> VolumeSnapshot:
    defaults = dict(
        name="db-snap-20261201",
        namespace="prod",
        ready_to_use=True,
        source_pvc="db-data",
        snapshot_class="csi-snapclass",
        age_days=3,
        owner="platform",
    )
    defaults.update(kwargs)
    return VolumeSnapshot(**defaults)


def test_clean_ok():
    results = check_snapshots([_snapshot()])
    assert results[0].verdict == "ok"
    assert results[0].issues == []


def test_not_ready_blocked():
    results = check_snapshots([_snapshot(ready_to_use=False)])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["not ready to use"]


def test_missing_source_blocked():
    results = check_snapshots([_snapshot(source_pvc="")])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["source PVC missing"]


def test_stale_risky():
    results = check_snapshots([_snapshot(age_days=45)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["stale snapshot"]


def test_no_snapshot_class_risky():
    results = check_snapshots([_snapshot(snapshot_class="")])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["no snapshot class"]


def test_missing_owner_risky():
    results = check_snapshots([_snapshot(owner="")])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["no owner"]


def test_blocked_beats_risky():
    results = check_snapshots(
        [_snapshot(ready_to_use=False, age_days=45, owner="")]
    )
    assert results[0].verdict == "blocked"
    assert results[0].issues == [
        "not ready to use",
        "stale snapshot",
        "no owner",
    ]


def test_age_boundary_ok():
    results = check_snapshots([_snapshot(age_days=30)])
    assert results[0].verdict == "ok"
    assert results[0].issues == []


def test_from_json_defaults():
    snapshots = snapshots_from_json([{"name": "bare"}])
    assert snapshots[0].namespace == "default"
    assert snapshots[0].ready_to_use is True
    assert snapshots[0].source_pvc == ""
    assert snapshots[0].age_days == 0


def test_markdown_counts():
    results = check_snapshots(
        [_snapshot(), _snapshot(name="db-snap-bad", ready_to_use=False)]
    )
    report = to_markdown(results)
    assert "- Snapshots checked: 2" in report
    assert "- OK: 1" in report
    assert "- Blocked: 1" in report
    assert (
        "| db-snap-bad | prod | no | db-data | csi-snapclass | 3d "
        "| platform | blocked | not ready to use |" in report
    )
