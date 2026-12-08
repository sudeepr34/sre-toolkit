"""CustomResourceDefinition audit.

A CRD with no served versions serves nothing at all, and one with
no structural schema accepts any shape — both are a contract that
only exists on paper. A CRD still serving a deprecated version
keeps clients on a path that will disappear, and one with no
storage version or no owner is unaccounted API surface. This
checks a JSON list of CustomResourceDefinitions and flags the
ones that serve nothing, accept anything, or are ownerless, so the
definition is fixed before the next upgrade breaks its clients.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class CustomResourceDefinition:
    name: str = "unnamed"
    versions_served: int = 1  # count of spec.versions with served: true
    has_storage_version: bool = True  # one served version is storage: true
    has_schema: bool = True  # openAPIV3Schema present on served versions
    deprecated_served: int = 0  # served versions marked deprecated
    owner: str = ""


@dataclass
class CustomResourceDefinitionResult:
    crd: CustomResourceDefinition
    verdict: str  # ok, risky, blocked
    issues: list  # e.g. ["no served versions"]


def check_crds(crds: list) -> list:
    results = []
    for item in crds:
        issues = []
        blocked = False
        if item.versions_served <= 0:
            issues.append("no served versions")
            blocked = True
        if not item.has_schema:
            issues.append("no structural schema")
            blocked = True
        if item.deprecated_served > 0:
            issues.append("deprecated versions served")
        if not item.has_storage_version:
            issues.append("no storage version")
        if not item.owner:
            issues.append("no owner")
        if blocked:
            verdict = "blocked"
        elif issues:
            verdict = "risky"
        else:
            verdict = "ok"
        results.append(CustomResourceDefinitionResult(item, verdict, issues))
    return results


def to_markdown(results: list) -> str:
    counts: dict[str, int] = {}
    for result in results:
        counts[result.verdict] = counts.get(result.verdict, 0) + 1
    lines = ["# CustomResourceDefinition audit", ""]
    lines.append(f"- CRDs checked: {len(results)}")
    lines.append(f"- OK: {counts.get('ok', 0)}")
    lines.append(f"- Risky: {counts.get('risky', 0)}")
    lines.append(f"- Blocked: {counts.get('blocked', 0)}")
    lines.append("")
    if not results:
        lines.append("No CRDs to check.")
        return "\n".join(lines) + "\n"
    lines.append("## CRDs")
    lines.append(
        "| CRD | Served | Storage | Schema | Deprecated | Owner "
        "| Verdict | Issues |"
    )
    lines.append(
        "| --- | ------ | ------- | ------ | ---------- | ----- "
        "| ------- | ------ |"
    )
    for result in sorted(results, key=lambda r: r.crd.name):
        item = result.crd
        storage = "yes" if item.has_storage_version else "no"
        schema = "yes" if item.has_schema else "no"
        owner = item.owner or "—"
        issues = ", ".join(result.issues) if result.issues else "—"
        lines.append(
            f"| {item.name} | {item.versions_served} | {storage} "
            f"| {schema} | {item.deprecated_served} | {owner} "
            f"| {result.verdict} | {issues} |"
        )
    return "\n".join(lines) + "\n"


def crds_from_json(data: list) -> list:
    return [
        CustomResourceDefinition(
            name=item.get("name", "unnamed"),
            versions_served=int(item.get("versions_served", 1)),
            has_storage_version=bool(item.get("has_storage_version", True)),
            has_schema=bool(item.get("has_schema", True)),
            deprecated_served=int(item.get("deprecated_served", 0)),
            owner=item.get("owner", ""),
        )
        for item in data
    ]
