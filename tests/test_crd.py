from sre_toolkit.crd import (
    check_crds,
    crds_from_json,
    to_markdown,
    CustomResourceDefinition,
)


def _crd(**kwargs) -> CustomResourceDefinition:
    defaults = dict(
        name="widgets.example.com",
        versions_served=2,
        has_storage_version=True,
        has_schema=True,
        deprecated_served=0,
        owner="platform",
    )
    defaults.update(kwargs)
    return CustomResourceDefinition(**defaults)


def test_clean_ok():
    results = check_crds([_crd()])
    assert results[0].verdict == "ok"
    assert results[0].issues == []


def test_no_served_versions_blocked():
    results = check_crds([_crd(versions_served=0)])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["no served versions"]


def test_no_schema_blocked():
    results = check_crds([_crd(has_schema=False)])
    assert results[0].verdict == "blocked"
    assert results[0].issues == ["no structural schema"]


def test_deprecated_risky():
    results = check_crds([_crd(deprecated_served=1)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["deprecated versions served"]


def test_no_storage_version_risky():
    results = check_crds([_crd(has_storage_version=False)])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["no storage version"]


def test_missing_owner_risky():
    results = check_crds([_crd(owner="")])
    assert results[0].verdict == "risky"
    assert results[0].issues == ["no owner"]


def test_blocked_beats_risky():
    results = check_crds(
        [_crd(versions_served=0, deprecated_served=1, owner="")]
    )
    assert results[0].verdict == "blocked"
    assert results[0].issues == [
        "no served versions",
        "deprecated versions served",
        "no owner",
    ]


def test_deprecated_boundary_ok():
    results = check_crds([_crd(deprecated_served=0)])
    assert results[0].verdict == "ok"
    assert results[0].issues == []


def test_from_json_defaults():
    crds = crds_from_json([{"name": "bare.example.com"}])
    assert crds[0].versions_served == 1
    assert crds[0].has_storage_version is True
    assert crds[0].has_schema is True
    assert crds[0].deprecated_served == 0
    assert crds[0].owner == ""


def test_markdown_counts():
    results = check_crds(
        [_crd(), _crd(name="broken.example.com", versions_served=0)]
    )
    report = to_markdown(results)
    assert "- CRDs checked: 2" in report
    assert "- OK: 1" in report
    assert "- Blocked: 1" in report
    assert (
        "| broken.example.com | 0 | yes | yes | 0 "
        "| platform | blocked | no served versions |" in report
    )
