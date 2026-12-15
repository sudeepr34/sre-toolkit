from sre_toolkit.lease import (
    Lease,
    check_leases,
    leases_from_json,
    to_markdown,
)


def _lease(**kwargs) -> Lease:
    defaults = dict(
        name="kube-scheduler",
        namespace="kube-system",
        holder="node-a_1234",
        lease_duration_seconds=15,
        renew_age_seconds=2,
        transitions=1,
        owner="platform",
    )
    defaults.update(kwargs)
    return Lease(**defaults)


def test_clean_ok():
    results = check_leases([_lease()])
    assert results[0].verdict == "ok"
    assert results[0].issues == []


def test_no_holder_blocked():
    results = check_leases([_lease(holder="")])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["no holder"]


def test_expired_lease_blocked():
    results = check_leases([_lease(renew_age_seconds=40)])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["lease expired"]


def test_stale_renewal_risky():
    results = check_leases([_lease(renew_age_seconds=10)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["renewal stale"]


def test_flapping_risky():
    results = check_leases([_lease(transitions=14)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["leadership flapping"]


def test_slow_failover_risky():
    results = check_leases(
        [_lease(lease_duration_seconds=120, renew_age_seconds=5)]
    )
    assert results[0].verdict == "risky"
    assert results[0].issues == ["slow failover"]


def test_missing_owner_risky():
    results = check_leases([_lease(owner="")])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["no owner"]


def test_blocked_beats_risky():
    results = check_leases(
        [_lease(holder="", transitions=20, owner="")]
    )
    assert results[0].verdict == "blocked"
    assert results[0].issues == [
        "no holder",
        "leadership flapping",
        "no owner",
    ]


def test_from_json_defaults():
    leases = leases_from_json([{"name": "leader", "holder": "a"}])
    assert leases[0].lease_duration_seconds == 15
    assert leases[0].renew_age_seconds == 0
    assert check_leases(leases)[0].verdict == "risky"  # no owner


def test_markdown_counts_and_empty():
    out = to_markdown(check_leases([_lease(), _lease(name="b", holder="")]))
    assert "- Leases checked: 2" in out
    assert "- Blocked: 1" in out
    assert "No leases to check." in to_markdown([])
