"""Lease audit.

A coordination.k8s.io Lease is how controllers elect a leader:
exactly one holder renews it, everyone else stands by. A lease
with no holder means nobody is leading — reconciliation quietly
stops while every pod looks healthy. A holder that stopped
renewing past the lease duration is the same outage with a name
attached: the leader is dead or wedged, and failover is waiting
on expiry. Frequent transitions mean leadership is flapping, and
a very long lease duration means failover will be slow when it
finally happens. This checks a JSON list of Leases and flags the
ones with no leader, a dead leader, or a flapping one, so the
election is fixed before the next reconcile is missed.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Lease:
    name: str = "unnamed"
    namespace: str = ""
    holder: str = ""  # spec.holderIdentity
    lease_duration_seconds: int = 15
    renew_age_seconds: int = 0  # seconds since spec.renewTime
    transitions: int = 0  # spec.leaseTransitions
    owner: str = ""


@dataclass
class LeaseResult:
    lease: Lease
    verdict: str  # ok, risky, blocked
    issues: list  # e.g. ["no holder"]


def check_leases(leases: list) -> list:
    results = []
    for item in leases:
        issues = []
        blocked = False
        if not item.holder:
            issues.append("no holder")
            blocked = True
        elif item.renew_age_seconds > item.lease_duration_seconds:
            issues.append("lease expired")
            blocked = True
        elif item.renew_age_seconds * 2 > item.lease_duration_seconds:
            issues.append("renewal stale")
        if item.transitions >= 10:
            issues.append("leadership flapping")
        if item.lease_duration_seconds > 60:
            issues.append("slow failover")
        if not item.owner:
            issues.append("no owner")
        if blocked:
            verdict = "blocked"
        elif issues:
            verdict = "risky"
        else:
            verdict = "ok"
        results.append(LeaseResult(item, verdict, issues))
    return results


def to_markdown(results: list) -> str:
    counts: dict[str, int] = {}
    for result in results:
        counts[result.verdict] = counts.get(result.verdict, 0) + 1
    lines = ["# Lease audit", ""]
    lines.append(f"- Leases checked: {len(results)}")
    lines.append(f"- OK: {counts.get('ok', 0)}")
    lines.append(f"- Risky: {counts.get('risky', 0)}")
    lines.append(f"- Blocked: {counts.get('blocked', 0)}")
    lines.append("")
    if not results:
        lines.append("No leases to check.")
        return "\n".join(lines) + "\n"
    lines.append("## Leases")
    lines.append(
        "| Lease | Namespace | Holder | Duration (s) | Renew age (s) "
        "| Transitions | Owner | Verdict | Issues |"
    )
    lines.append(
        "| ----- | --------- | ------ | ------------ | ------------- "
        "| ----------- | ----- | ------- | ------ |"
    )
    for result in sorted(results, key=lambda r: r.lease.name):
        item = result.lease
        namespace = item.namespace or "—"
        holder = item.holder or "—"
        owner = item.owner or "—"
        issues = ", ".join(result.issues) if result.issues else "—"
        lines.append(
            f"| {item.name} | {namespace} | {holder} "
            f"| {item.lease_duration_seconds} "
            f"| {item.renew_age_seconds} | {item.transitions} "
            f"| {owner} | {result.verdict} | {issues} |"
        )
    return "\n".join(lines) + "\n"


def leases_from_json(data: list) -> list:
    return [
        Lease(
            name=item.get("name", "unnamed"),
            namespace=item.get("namespace", ""),
            holder=item.get("holder", ""),
            lease_duration_seconds=int(
                item.get("lease_duration_seconds", 15)
            ),
            renew_age_seconds=int(item.get("renew_age_seconds", 0)),
            transitions=int(item.get("transitions", 0)),
            owner=item.get("owner", ""),
        )
        for item in data
    ]
