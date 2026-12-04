"""ReplicaSet audit.

A ReplicaSet with no available replicas is a deployment that
stopped serving, and one with no owning Deployment still serving
traffic is unmanaged — nobody will roll it, scale it, or notice
when it degrades. A superseded revision that keeps serving pods
is a rollback that never finished. This checks a JSON list of
ReplicaSets and flags the ones that are down, orphaned, degraded,
or stale, so the set is fixed before the next rollout strands it.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ReplicaSet:
    name: str = "unnamed"
    namespace: str = "default"
    desired: int = 1  # spec.replicas; 0 means scaled to zero
    available: int = 0  # status.availableReplicas
    ready: int = 0  # status.readyReplicas
    owner: str = ""  # owning Deployment name; empty means orphaned
    revision: int = 1  # deployment.kubernetes.io/revision
    latest_revision: int = 1  # current revision of the owning Deployment


@dataclass
class ReplicaSetResult:
    replicaset: ReplicaSet
    verdict: str  # ok, risky, blocked
    issues: list  # e.g. ["no available replicas"]


def check_replicasets(replicasets: list) -> list:
    results = []
    for item in replicasets:
        issues = []
        blocked = False
        if item.desired > 0 and item.available == 0:
            issues.append("no available replicas")
            blocked = True
        if not item.owner and item.available > 0:
            issues.append("orphaned, still serving")
            blocked = True
        if 0 < item.available < item.desired:
            issues.append("degraded")
        if item.ready < item.available:
            issues.append("not ready")
        if (
            item.owner
            and item.revision < item.latest_revision
            and item.available > 0
        ):
            issues.append("superseded revision still serving")
        if not item.owner:
            issues.append("no owner")
        if blocked:
            verdict = "blocked"
        elif issues:
            verdict = "risky"
        else:
            verdict = "ok"
        results.append(ReplicaSetResult(item, verdict, issues))
    return results


def to_markdown(results: list) -> str:
    counts: dict[str, int] = {}
    for result in results:
        counts[result.verdict] = counts.get(result.verdict, 0) + 1
    lines = ["# ReplicaSet audit", ""]
    lines.append(f"- ReplicaSets checked: {len(results)}")
    lines.append(f"- OK: {counts.get('ok', 0)}")
    lines.append(f"- Risky: {counts.get('risky', 0)}")
    lines.append(f"- Blocked: {counts.get('blocked', 0)}")
    lines.append("")
    if not results:
        lines.append("No ReplicaSets to check.")
        return "\n".join(lines) + "\n"
    lines.append("## ReplicaSets")
    lines.append(
        "| ReplicaSet | Namespace | Desired | Available | Ready "
        "| Owner | Revision | Verdict | Issues |"
    )
    lines.append(
        "| ---------- | --------- | ------- | --------- | ----- "
        "| ----- | -------- | ------- | ------ |"
    )
    for result in sorted(
        results, key=lambda r: (r.replicaset.namespace, r.replicaset.name)
    ):
        item = result.replicaset
        owner = item.owner or "—"
        revision = f"{item.revision}/{item.latest_revision}"
        issues = ", ".join(result.issues) if result.issues else "—"
        lines.append(
            f"| {item.name} | {item.namespace} | {item.desired} "
            f"| {item.available} | {item.ready} | {owner} | {revision} "
            f"| {result.verdict} | {issues} |"
        )
    return "\n".join(lines) + "\n"


def replicasets_from_json(data: list) -> list:
    return [
        ReplicaSet(
            name=item.get("name", "unnamed"),
            namespace=item.get("namespace", "default"),
            desired=int(item.get("desired", 1)),
            available=int(item.get("available", 0)),
            ready=int(item.get("ready", 0)),
            owner=item.get("owner", ""),
            revision=int(item.get("revision", 1)),
            latest_revision=int(item.get("latest_revision", 1)),
        )
        for item in data
    ]
