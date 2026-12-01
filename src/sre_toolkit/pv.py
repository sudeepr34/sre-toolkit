"""PersistentVolume audit.

A PersistentVolume in Failed phase is dead storage, and one in
Released phase still holds the previous claim's data while no
new claim can bind to it — both need an operator, not a retry.
A Bound volume with reclaim Delete loses its data the moment
its claim is deleted, and a volume with no storage class or no
owner is unaccounted capacity nobody will defend in an incident.
This checks a JSON list of PersistentVolumes and flags the ones
that are failed, released, unprotected, or ownerless, so the
volume is fixed before a pod loses its data — or never gets it.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class PersistentVolume:
    name: str = "unnamed"
    capacity_gi: int = 0  # requested capacity in Gi; 0 means unset
    phase: str = "Available"  # Available, Bound, Released, Failed, Pending
    reclaim: str = "Retain"  # Retain, Delete, Recycle
    storage_class: str = ""  # empty means no storage class
    claim: str = ""  # bound PVC name; empty means unbound
    owner: str = ""


@dataclass
class PersistentVolumeResult:
    volume: PersistentVolume
    verdict: str  # ok, risky, blocked
    issues: list  # e.g. ["failed phase"]


def check_pvs(volumes: list) -> list:
    results = []
    for item in volumes:
        issues = []
        blocked = False
        if item.phase == "Failed":
            issues.append("failed phase")
            blocked = True
        if item.phase == "Released":
            issues.append("released, data orphaned")
            blocked = True
        if item.phase == "Bound" and not item.claim:
            issues.append("bound with no claim")
            blocked = True
        if item.capacity_gi <= 0:
            issues.append("no capacity")
        if item.reclaim == "Delete":
            issues.append("reclaim Delete loses data")
        if not item.storage_class:
            issues.append("no storage class")
        if not item.owner:
            issues.append("no owner")
        if blocked:
            verdict = "blocked"
        elif issues:
            verdict = "risky"
        else:
            verdict = "ok"
        results.append(PersistentVolumeResult(item, verdict, issues))
    return results


def to_markdown(results: list) -> str:
    counts: dict[str, int] = {}
    for result in results:
        counts[result.verdict] = counts.get(result.verdict, 0) + 1
    lines = ["# PersistentVolume audit", ""]
    lines.append(f"- Volumes checked: {len(results)}")
    lines.append(f"- OK: {counts.get('ok', 0)}")
    lines.append(f"- Risky: {counts.get('risky', 0)}")
    lines.append(f"- Blocked: {counts.get('blocked', 0)}")
    lines.append("")
    if not results:
        lines.append("No volumes to check.")
        return "\n".join(lines) + "\n"
    lines.append("## Volumes")
    lines.append(
        "| Volume | Capacity | Phase | Reclaim | StorageClass | Claim "
        "| Owner | Verdict | Issues |"
    )
    lines.append(
        "| ------ | -------- | ----- | ------- | ------------ | ----- "
        "| ----- | ------- | ------ |"
    )
    for result in sorted(results, key=lambda r: r.volume.name):
        item = result.volume
        capacity = f"{item.capacity_gi}Gi" if item.capacity_gi > 0 else "—"
        storage_class = item.storage_class or "—"
        claim = item.claim or "—"
        owner = item.owner or "—"
        issues = ", ".join(result.issues) if result.issues else "—"
        lines.append(
            f"| {item.name} | {capacity} | {item.phase} | {item.reclaim} "
            f"| {storage_class} | {claim} | {owner} | {result.verdict} "
            f"| {issues} |"
        )
    return "\n".join(lines) + "\n"


def pvs_from_json(data: list) -> list:
    return [
        PersistentVolume(
            name=item.get("name", "unnamed"),
            capacity_gi=int(item.get("capacity_gi", 0)),
            phase=item.get("phase", "Available"),
            reclaim=item.get("reclaim", "Retain"),
            storage_class=item.get("storage_class", ""),
            claim=item.get("claim", ""),
            owner=item.get("owner", ""),
        )
        for item in data
    ]
