from sre_toolkit.pv import (
    check_pvs,
    pvs_from_json,
    to_markdown,
    PersistentVolume,
)


def _volume(**kwargs) -> PersistentVolume:
    defaults = dict(
        name="pv-data",
        capacity_gi=100,
        phase="Bound",
        reclaim="Retain",
        storage_class="fast",
        claim="data-pvc",
        owner="platform",
    )
    defaults.update(kwargs)
    return PersistentVolume(**defaults)


def test_clean_ok():
    results = check_pvs([_volume()])
    assert results[0].verdict == "ok"
    assert results[0].issues == []


def test_failed_phase_blocked():
    results = check_pvs([_volume(phase="Failed")])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["failed phase"]


def test_released_phase_blocked():
    results = check_pvs([_volume(phase="Released")])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["released, data orphaned"]


def test_bound_no_claim_blocked():
    results = check_pvs([_volume(claim="")])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["bound with no claim"]


def test_delete_reclaim_risky():
    results = check_pvs([_volume(reclaim="Delete")])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["reclaim Delete loses data"]


def test_no_storage_class_risky():
    results = check_pvs([_volume(storage_class="")])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["no storage class"]


def test_missing_owner_risky():
    results = check_pvs([_volume(owner="")])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["no owner"]


def test_no_capacity_risky():
    results = check_pvs([_volume(capacity_gi=0)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["no capacity"]


def test_blocked_beats_risky():
    results = check_pvs(
        [_volume(phase="Failed", reclaim="Delete", owner="")]
    )
    assert results[0].verdict == "blocked"
    assert results[0].issues == [
        "failed phase",
        "reclaim Delete loses data",
        "no owner",
    ]


def test_markdown_counts():
    results = check_pvs([_volume(), _volume(name="pv-bad", phase="Failed")])
    report = to_markdown(results)
    assert "- Volumes checked: 2" in report
    assert "- OK: 1" in report
    assert "- Blocked: 1" in report
    assert (
        "| pv-bad | 100Gi | Failed | Retain | fast | data-pvc | platform "
        "| blocked | failed phase |" in report
    )
