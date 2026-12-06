"""VolumeSnapshot audit.

A VolumeSnapshot that is not ready to use cannot restore anything,
and one whose source PVC is gone has nothing left to restore from
— both are a backup that only exists on paper. A snapshot older
than 30 days with no retention policy behind it is storage nobody
will defend, and one with no snapshot class or no owner is
unaccounted capacity. This checks a JSON list of VolumeSnapshots
and flags the ones that cannot restore, are stale, or are
ownerless, so the snapshot is fixed before the restore that needs
it.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class VolumeSnapshot:
    name: str = "unnamed"
    namespace: str = "default"
    ready_to_use: bool = True  # status.readyToUse
    source_pvc: str = ""  # spec.source.persistentVolumeClaimName
    snapshot_class: str = ""  # spec.volumeSnapshotClassName
    age_days: int = 0  # days since creationTimestamp
    owner: str = ""


@dataclass
class VolumeSnapshotResult:
    snapshot: VolumeSnapshot
    verdict: str  # ok, risky, blocked
    issues: list  # e.g. ["not ready to use"]


def check_snapshots(snapshots: list) -> list:
    results = []
    for item in snapshots:
        issues = []
        blocked = False
        if not item.ready_to_use:
            issues.append("not ready to use")
            blocked = True
        if not item.source_pvc:
            issues.append("source PVC missing")
            blocked = True
        if item.age_days > 30:
            issues.append("stale snapshot")
        if not item.snapshot_class:
            issues.append("no snapshot class")
        if not item.owner:
            issues.append("no owner")
        if blocked:
            verdict = "blocked"
        elif issues:
            verdict = "risky"
        else:
            verdict = "ok"
        results.append(VolumeSnapshotResult(item, verdict, issues))
    return results


def to_markdown(results: list) -> str:
    counts: dict[str, int] = {}
    for result in results:
        counts[result.verdict] = counts.get(result.verdict, 0) + 1
    lines = ["# VolumeSnapshot audit", ""]
    lines.append(f"- Snapshots checked: {len(results)}")
    lines.append(f"- OK: {counts.get('ok', 0)}")
    lines.append(f"- Risky: {counts.get('risky', 0)}")
    lines.append(f"- Blocked: {counts.get('blocked', 0)}")
    lines.append("")
    if not results:
        lines.append("No snapshots to check.")
        return "\n".join(lines) + "\n"
    lines.append("## Snapshots")
    lines.append(
        "| Snapshot | Namespace | Ready | Source PVC "
        "| SnapshotClass | Age | Owner | Verdict | Issues |"
    )
    lines.append(
        "| -------- | --------- | ----- | ---------- "
        "| ------------- | --- | ----- | ------- | ------ |"
    )
    for result in sorted(
        results, key=lambda r: (r.snapshot.namespace, r.snapshot.name)
    ):
        item = result.snapshot
        ready = "yes" if item.ready_to_use else "no"
        source_pvc = item.source_pvc or "—"
        snapshot_class = item.snapshot_class or "—"
        owner = item.owner or "—"
        issues = ", ".join(result.issues) if result.issues else "—"
        lines.append(
            f"| {item.name} | {item.namespace} | {ready} "
            f"| {source_pvc} | {snapshot_class} | {item.age_days}d "
            f"| {owner} | {result.verdict} | {issues} |"
        )
    return "\n".join(lines) + "\n"


def snapshots_from_json(data: list) -> list:
    return [
        VolumeSnapshot(
            name=item.get("name", "unnamed"),
            namespace=item.get("namespace", "default"),
            ready_to_use=bool(item.get("ready_to_use", True)),
            source_pvc=item.get("source_pvc", ""),
            snapshot_class=item.get("snapshot_class", ""),
            age_days=int(item.get("age_days", 0)),
            owner=item.get("owner", ""),
        )
        for item in data
    ]
