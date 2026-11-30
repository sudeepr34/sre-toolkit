"""Gateway API route audit.

An HTTPRoute with no parent Gateway is dead config — it never
receives traffic — and one with no backend service routes
nowhere. A route without TLS serves traffic in the clear, and
a catch-all hostname silently swallows traffic meant for
another route. This checks a JSON list of Gateway API routes
and flags the ones that are unattached, backend-less, insecure,
or ownerless, so the route is fixed before traffic lands on
the wrong service — or nowhere at all.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class GatewayRoute:
    name: str = "unnamed"
    namespace: str = "default"
    parent: str = ""  # Gateway the route attaches to; empty means unattached
    backend: str = ""  # backend Service name; empty means no backend
    tls: bool = False
    hostname: str = ""  # empty means catch-all (matches every hostname)
    owner: str = ""


@dataclass
class GatewayRouteResult:
    route: GatewayRoute
    verdict: str  # ok, risky, blocked
    issues: list  # e.g. ["no parent gateway"]


def check_gateway(routes: list) -> list:
    results = []
    for item in routes:
        issues = []
        blocked = False
        if not item.parent:
            issues.append("no parent gateway")
            blocked = True
        if not item.backend:
            issues.append("no backend service")
            blocked = True
        if not item.tls:
            issues.append("no TLS")
        if not item.hostname:
            issues.append("catch-all hostname")
        if not item.owner:
            issues.append("no owner")
        if blocked:
            verdict = "blocked"
        elif issues:
            verdict = "risky"
        else:
            verdict = "ok"
        results.append(GatewayRouteResult(item, verdict, issues))
    return results


def to_markdown(results: list) -> str:
    counts: dict[str, int] = {}
    for result in results:
        counts[result.verdict] = counts.get(result.verdict, 0) + 1
    lines = ["# Gateway route audit", ""]
    lines.append(f"- Routes checked: {len(results)}")
    lines.append(f"- OK: {counts.get('ok', 0)}")
    lines.append(f"- Risky: {counts.get('risky', 0)}")
    lines.append(f"- Blocked: {counts.get('blocked', 0)}")
    lines.append("")
    if not results:
        lines.append("No routes to check.")
        return "\n".join(lines) + "\n"
    lines.append("## Routes")
    lines.append(
        "| Route | Namespace | Parent | Backend | TLS | Hostname | Owner "
        "| Verdict | Issues |"
    )
    lines.append(
        "| ----- | --------- | ------ | ------- | --- | -------- | ----- "
        "| ------- | ------ |"
    )
    for result in sorted(
        results, key=lambda r: (r.route.namespace, r.route.name)
    ):
        item = result.route
        parent = item.parent or "—"
        backend = item.backend or "—"
        tls = "yes" if item.tls else "no"
        hostname = item.hostname or "—"
        owner = item.owner or "—"
        issues = ", ".join(result.issues) if result.issues else "—"
        lines.append(
            f"| {item.name} | {item.namespace} | {parent} | "
            f"{backend} | {tls} | {hostname} | {owner} | {result.verdict} | "
            f"{issues} |"
        )
    return "\n".join(lines) + "\n"


def gateway_from_json(data: list) -> list:
    return [
        GatewayRoute(
            name=item.get("name", "unnamed"),
            namespace=item.get("namespace", "default"),
            parent=item.get("parent", ""),
            backend=item.get("backend", ""),
            tls=bool(item.get("tls", False)),
            hostname=item.get("hostname", ""),
            owner=item.get("owner", ""),
        )
        for item in data
    ]
