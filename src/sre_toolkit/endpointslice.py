"""EndpointSlice audit.

An EndpointSlice is what a Service actually routes to: the
discovery.k8s.io/v1 EndpointSlice objects are what kube-proxy and
the ingress controllers watch, and the legacy Endpoints object is
only a shadow of them. A slice with no endpoints serves nothing —
the Service looks healthy while every request has nowhere to go.
A slice whose endpoints are all unready is the same outage with
backends attached, and an orphaned slice (its Service deleted,
the slice left behind) is stale discovery state that can send
traffic to dead pods. This checks a JSON list of EndpointSlices
and flags the ones that route nowhere, route to unready backends,
or belong to no Service, so the slice is fixed before the next
request 503s.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class EndpointSlice:
    name: str = "unnamed"
    service: str = ""  # owning Service name (kubernetes.io/service-name label)
    endpoints: int = 1  # count of addresses in the slice
    ready: int = 1  # count of addresses with ready: true
    orphaned: bool = False  # owning Service no longer exists
    owner: str = ""


@dataclass
class EndpointSliceResult:
    slice: EndpointSlice
    verdict: str  # ok, risky, blocked
    issues: list  # e.g. ["no endpoints"]


def check_slices(slices: list) -> list:
    results = []
    for item in slices:
        issues = []
        blocked = False
        if item.endpoints <= 0:
            issues.append("no endpoints")
            blocked = True
        elif item.ready <= 0:
            issues.append("no ready endpoints")
            blocked = True
        if 0 < item.ready < item.endpoints:
            issues.append("endpoints not ready")
        if item.orphaned:
            issues.append("owning service missing")
        if not item.owner:
            issues.append("no owner")
        if blocked:
            verdict = "blocked"
        elif issues:
            verdict = "risky"
        else:
            verdict = "ok"
        results.append(EndpointSliceResult(item, verdict, issues))
    return results


def to_markdown(results: list) -> str:
    counts: dict[str, int] = {}
    for result in results:
        counts[result.verdict] = counts.get(result.verdict, 0) + 1
    lines = ["# EndpointSlice audit", ""]
    lines.append(f"- Slices checked: {len(results)}")
    lines.append(f"- OK: {counts.get('ok', 0)}")
    lines.append(f"- Risky: {counts.get('risky', 0)}")
    lines.append(f"- Blocked: {counts.get('blocked', 0)}")
    lines.append("")
    if not results:
        lines.append("No slices to check.")
        return "\n".join(lines) + "\n"
    lines.append("## Slices")
    lines.append(
        "| Slice | Service | Endpoints | Ready | Orphaned | Owner "
        "| Verdict | Issues |"
    )
    lines.append(
        "| --- | ------- | --------- | ----- | -------- | ----- "
        "| ------- | ------ |"
    )
    for result in sorted(results, key=lambda r: r.slice.name):
        item = result.slice
        orphaned = "yes" if item.orphaned else "no"
        service = item.service or "—"
        owner = item.owner or "—"
        issues = ", ".join(result.issues) if result.issues else "—"
        lines.append(
            f"| {item.name} | {service} | {item.endpoints} "
            f"| {item.ready} | {orphaned} | {owner} "
            f"| {result.verdict} | {issues} |"
        )
    return "\n".join(lines) + "\n"


def slices_from_json(data: list) -> list:
    return [
        EndpointSlice(
            name=item.get("name", "unnamed"),
            service=item.get("service", ""),
            endpoints=int(item.get("endpoints", 1)),
            ready=int(item.get("ready", 1)),
            orphaned=bool(item.get("orphaned", False)),
            owner=item.get("owner", ""),
        )
        for item in data
    ]
