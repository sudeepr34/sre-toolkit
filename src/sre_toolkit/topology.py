"""Workload topology-spread audit.

A multi-replica workload confined to one zone loses everything in
that zone's outage -- the same failure the day-60 drill's
topology-aware routing question drills into. A workload spread
across only two zones still loses half its capacity, and a
maxSkew above 1 lets the scheduler pile replicas into one zone
even when three zones exist. This checks a JSON list of workloads
and flags the ones confined to a single zone, spread across fewer
than three zones, running a single replica, skewed, or ownerless,
so the spread is fixed before the next zone failure.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Workload:
    name: str = "unnamed"
    namespace: str = "default"
    replicas: int = 1
    zones: int = 1
    max_skew: int = 1
    owner: str = ""


@dataclass
class TopologyResult:
    workload: Workload
    verdict: str  # ok, risky, blocked
    issues: list  # e.g. ["single-zone deployment"]


def check_topology(workloads: list) -> list:
    results = []
    for item in workloads:
        issues = []
        blocked = False
        if item.replicas > 1 and item.zones <= 1:
            issues.append("single-zone deployment")
            blocked = True
        if item.replicas == 1:
            issues.append("single replica")
        if 1 < item.zones < 3:
            issues.append("fewer than 3 zones")
        if item.max_skew > 1:
            issues.append("maxSkew above 1")
        if not item.owner:
            issues.append("no owner")
        if blocked:
            verdict = "blocked"
        elif issues:
            verdict = "risky"
        else:
            verdict = "ok"
        results.append(TopologyResult(item, verdict, issues))
    return results


def to_markdown(results: list) -> str:
    counts: dict[str, int] = {}
    for result in results:
        counts[result.verdict] = counts.get(result.verdict, 0) + 1
    lines = ["# Workload topology-spread audit", ""]
    lines.append(f"- Workloads checked: {len(results)}")
    lines.append(f"- OK: {counts.get('ok', 0)}")
    lines.append(f"- Risky: {counts.get('risky', 0)}")
    lines.append(f"- Blocked: {counts.get('blocked', 0)}")
    lines.append("")
    if not results:
        lines.append("No workloads to check.")
        return "\n".join(lines) + "\n"
    lines.append("## Workloads")
    lines.append(
        "| Workload | Namespace | Replicas | Zones | MaxSkew | Owner | Verdict | Issues |"
    )
    lines.append(
        "| -------- | --------- | -------- | ----- | ------- | ----- | ------- | ------ |"
    )
    for result in sorted(
        results, key=lambda r: (r.workload.namespace, r.workload.name)
    ):
        item = result.workload
        owner = item.owner or "—"
        issues = ", ".join(result.issues) if result.issues else "—"
        lines.append(
            f"| {item.name} | {item.namespace} | {item.replicas} | "
            f"{item.zones} | {item.max_skew} | {owner} | {result.verdict} | "
            f"{issues} |"
        )
    return "\n".join(lines) + "\n"


def topology_from_json(data: list) -> list:
    return [
        Workload(
            name=item.get("name", "unnamed"),
            namespace=item.get("namespace", "default"),
            replicas=int(item.get("replicas", 1)),
            zones=int(item.get("zones", 1)),
            max_skew=int(item.get("max_skew", 1)),
            owner=item.get("owner", ""),
        )
        for item in data
    ]
