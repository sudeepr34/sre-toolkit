"""Command line interface for sre-toolkit."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime
from pathlib import Path

from .alert_noise import noise_report
from .brief import brief_markdown
from .comms import STATUSES, StatusUpdate, status_page_from_dict
from .handoff import Handoff, handoff_from_dict
from .log_triage import error_rate, summarize
from .postmortem import Postmortem, postmortem_from_dict
from .runbook import db_failover_runbook
from .slo import slo_assessment_from_dict
from .deploy import deploy_gate_from_dict, parse_datetime
from .escalate import escalation_book_from_dict
from .backup import check_backups, records_from_json, to_markdown
from .cost import (
    records_from_json as cost_records_from_json,
    to_markdown as cost_to_markdown,
)
from .audit import diff_configs, to_markdown as audit_to_markdown
from .canary import CanaryAnalysis
from .pvc import check_volumes as pvc_check_volumes
from .pvc import to_markdown as pvc_to_markdown
from .pvc import volumes_from_json as pvc_volumes_from_json
from .quota import check_quotas as quota_check_quotas
from .quota import namespaces_from_json as quota_namespaces_from_json
from .quota import to_markdown as quota_to_markdown
from .replicas import check_replicas as replicas_check_replicas
from .replicas import deployments_from_json as replicas_deployments_from_json
from .replicas import to_markdown as replicas_to_markdown
from .network import check_network as network_check_network
from .network import to_markdown as network_to_markdown
from .network import workloads_from_json as network_workloads_from_json
from .autoscale import check_autoscale as autoscale_check_autoscale
from .autoscale import to_markdown as autoscale_to_markdown
from .autoscale import workloads_from_json as autoscale_workloads_from_json
from .ingress import check_ingresses as ingress_check_ingresses
from .ingress import ingresses_from_json as ingress_ingresses_from_json
from .ingress import to_markdown as ingress_to_markdown
from .jobs import check_jobs as jobs_check_jobs
from .jobs import jobs_from_json as jobs_jobs_from_json
from .jobs import to_markdown as jobs_to_markdown
from .tfplan import changes_from_json as tfplan_changes_from_json
from .tfplan import check_plan as tfplan_check_plan
from .tfplan import to_markdown as tfplan_to_markdown
from .cron import check_crons as cron_check_crons
from .cron import crons_from_json as cron_crons_from_json
from .cron import to_markdown as cron_to_markdown
from .rbac import bindings_from_json as rbac_bindings_from_json
from .rbac import check_bindings as rbac_check_bindings
from .rbac import to_markdown as rbac_to_markdown
from .image import check_images as image_check_images
from .image import images_from_json as image_images_from_json
from .image import to_markdown as image_to_markdown
from .pdb import check_pdbs as pdb_check_pdbs
from .pdb import pdbs_from_json as pdb_pdbs_from_json
from .pdb import to_markdown as pdb_to_markdown
from .storageclass import check_storage_classes as sc_check_classes
from .storageclass import storage_classes_from_json as sc_classes_from_json
from .storageclass import to_markdown as sc_to_markdown
from .statefulset import check_stateful_sets as sts_check_sets
from .statefulset import stateful_sets_from_json as sts_sets_from_json
from .statefulset import to_markdown as sts_to_markdown
from .daemonset import check_daemon_sets as ds_check_sets
from .daemonset import daemon_sets_from_json as ds_sets_from_json
from .daemonset import to_markdown as ds_to_markdown
from .configmap import check_config_maps as cm_check_maps
from .configmap import config_maps_from_json as cm_maps_from_json
from .configmap import to_markdown as cm_to_markdown
from .webhook import check_webhooks as wh_check_webhooks
from .webhook import to_markdown as wh_to_markdown
from .webhook import webhooks_from_json as wh_webhooks_from_json
from .priority import check_priority_classes as pc_check_classes
from .priority import priority_classes_from_json as pc_classes_from_json
from .priority import to_markdown as pc_to_markdown
from .namespace import check_namespaces as ns_check_namespaces
from .namespace import namespaces_from_json as ns_namespaces_from_json
from .namespace import to_markdown as ns_to_markdown
from .serviceaccount import check_service_accounts as sa_check_accounts
from .serviceaccount import service_accounts_from_json as sa_accounts_from_json
from .serviceaccount import to_markdown as sa_to_markdown
from .limitrange import check_limit_ranges as lr_check_ranges
from .limitrange import limit_ranges_from_json as lr_ranges_from_json
from .limitrange import to_markdown as lr_to_markdown
from .podsecurity import check_pod_security as ps_check_pods
from .podsecurity import pod_security_from_json as ps_pods_from_json
from .podsecurity import to_markdown as ps_to_markdown
from .endpoints import check_endpoints as ep_check_services
from .endpoints import endpoints_from_json as ep_services_from_json
from .endpoints import to_markdown as ep_to_markdown
from .topology import check_topology as tp_check_workloads
from .topology import topology_from_json as tp_workloads_from_json
from .topology import to_markdown as tp_to_markdown
from .gateway import check_gateway as gw_check_routes
from .gateway import gateway_from_json as gw_routes_from_json
from .gateway import to_markdown as gw_to_markdown
from .pv import check_pvs as pv_check_volumes
from .pv import pvs_from_json as pv_volumes_from_json
from .pv import to_markdown as pv_to_markdown
from .replicaset import check_replicasets as rs_check_replicasets
from .replicaset import replicasets_from_json as rs_replicasets_from_json
from .replicaset import to_markdown as rs_to_markdown
from .snapshot import check_snapshots as sn_check_snapshots
from .snapshot import snapshots_from_json as sn_snapshots_from_json
from .snapshot import to_markdown as sn_to_markdown
from .crd import check_crds as crd_check_crds
from .crd import crds_from_json as crd_crds_from_json
from .crd import to_markdown as crd_to_markdown
from .endpointslice import check_slices as es_check_slices
from .endpointslice import slices_from_json as es_slices_from_json
from .endpointslice import to_markdown as es_to_markdown
from .lease import check_leases as lease_check_leases
from .lease import leases_from_json as lease_leases_from_json
from .lease import to_markdown as lease_to_markdown
from .nodes import check_nodes as nodes_check_nodes
from .nodes import nodes_from_json as nodes_nodes_from_json
from .nodes import to_markdown as nodes_to_markdown
from .migrations import check_migrations as migrations_check_migrations
from .migrations import migrations_from_json as migrations_migrations_from_json
from .migrations import to_markdown as migrations_to_markdown
from .releases import check_releases as releases_check_releases
from .releases import releases_from_json as releases_releases_from_json
from .releases import to_markdown as releases_to_markdown
from .inventory import check_hosts as inventory_check_hosts
from .inventory import hosts_from_json as inventory_hosts_from_json
from .inventory import to_markdown as inventory_to_markdown
from .pods import check_pods as pods_check_pods
from .pods import pods_from_json as pods_pods_from_json
from .pods import to_markdown as pods_to_markdown
from .maintenance import check_window as maintenance_check_window
from .maintenance import freezes_from_json as maintenance_freezes_from_json
from .maintenance import to_markdown as maintenance_to_markdown
from .schedule import coverage_pct as schedule_coverage_pct
from .schedule import find_gaps as schedule_find_gaps
from .schedule import shifts_from_json as schedule_shifts_from_json
from .schedule import to_markdown as schedule_to_markdown
from .vuln import check_vulns as vuln_check_vulns
from .vuln import findings_from_json as vuln_findings_from_json
from .vuln import to_markdown as vuln_to_markdown
from .change import changes_from_json as change_changes_from_json
from .change import find_collisions as change_find_collisions
from .change import to_markdown as change_to_markdown
from .events import events_from_json as events_events_from_json
from .events import find_bursts as events_find_bursts
from .events import find_correlated as events_find_correlated
from .events import to_markdown as events_to_markdown
from .rollback import check_rollback as rollback_check_rollback
from .rollback import records_from_json as rollback_records_from_json
from .rollback import to_markdown as rollback_to_markdown
from .secrets import attention_needed as secrets_attention_needed
from .secrets import audit_issues as secrets_audit_issues
from .secrets import check_secrets as secrets_check_secrets
from .secrets import records_from_json as secrets_records_from_json
from .secrets import to_markdown as secrets_to_markdown
from .sla import check_sla as sla_check_sla
from .sla import records_from_json as sla_records_from_json
from .sla import to_markdown as sla_to_markdown
from .dns import check_dns as dns_check_dns
from .dns import to_markdown as dns_to_markdown
from .flags import audit_flags as flags_audit_flags
from .flags import flags_from_json as flags_from_json_fn
from .flags import to_markdown as flags_to_markdown
from .trace import spans_from_json as trace_spans_from_json
from .trace import to_markdown as trace_to_markdown
from .trace import error_spans as trace_error_spans
from .cert import check_certs as cert_check_certs
from .cert import records_from_json as cert_records_from_json
from .cert import to_markdown as cert_to_markdown
from .cert import attention_needed as cert_attention_needed
from .latency import analyze as latency_analyze
from .latency import to_markdown as latency_to_markdown
from .dora import (
    in_window,
    records_from_json as dora_records_from_json,
    to_markdown as dora_to_markdown,
)
from .health import checks_from_json as health_checks_from_json
from .health import to_markdown as health_to_markdown
from .health import overall_status
from .service import (
    audit_services,
    services_from_json,
    to_markdown as service_to_markdown,
)
from .probe import probe_url, to_markdown as probe_to_markdown
from .queue import (
    check_queues,
    snapshots_from_json as queue_snapshots_from_json,
    to_markdown as queue_to_markdown,
)
from .rollout import (
    check_rollouts,
    rollouts_from_json,
    to_markdown as rollout_to_markdown,
)
from .retention import (
    check_retention,
    records_from_json as retention_records_from_json,
    to_markdown as retention_to_markdown,
)
from .dependency import graph_from_json
from .monitor import lint_rules, rules_from_json, to_markdown as monitor_to_markdown
from .toil import entries_from_json as toil_entries_from_json
from .toil import to_markdown as toil_to_markdown
from .capacity import CapacityPlan
from .drill import get_scenario, list_scenarios
from .incident import IncidentStore
from .oncall import rotation_from_dict, parse_date
from .review import weekly_review_from_postmortems


def cmd_logs(args: argparse.Namespace) -> int:
    with open(args.file) as handle:
        summary = summarize(handle, top_n=args.top)
    print(f"lines: {summary.total} (parsed {summary.parsed})")
    print("by level:")
    for level, count in sorted(summary.by_level.items()):
        print(f"  {level}: {count}")
    print(f"error rate: {error_rate(summary):.1%}")
    if summary.top_errors:
        print("top errors:")
        for message, count in summary.top_errors:
            print(f"  [{count}x] {message[:120]}")
    return 0


def cmd_alerts(args: argparse.Namespace) -> int:
    with open(args.file) as handle:
        alerts = json.load(handle)
    report = noise_report(alerts, top_n=args.top)
    print(
        f"total alerts: {report['total_alerts']} "
        f"({report['unique_fingerprints']} unique)"
    )
    print(f"duplicates suppressed: {report['duplicates_suppressed']}")
    if report["flapping"]:
        print("flapping:")
        for fp in report["flapping"]:
            print(f"  {fp}")
    if report["top_groups"]:
        print("top groups:")
        for group in report["top_groups"]:
            flap = " [FLAPPING]" if group["flapping"] else ""
            print(f"  [{group['count']}x] {group['name']}{flap}")
    return 0


def cmd_runbook(args: argparse.Namespace) -> int:
    runbook = db_failover_runbook()
    if args.complete:
        for raw in args.complete.split(","):
            runbook.complete(int(raw.strip()) - 1)
    print(runbook.to_markdown())
    nxt = runbook.next_step
    if nxt is not None:
        print(f"\nnext step: {nxt.title} (owner: {nxt.owner})")
    return 0


def cmd_postmortem(args: argparse.Namespace) -> int:
    if args.file:
        with open(args.file) as handle:
            postmortem = postmortem_from_dict(json.load(handle))
        for field in ("title", "date", "severity"):
            value = getattr(args, field)
            if value:
                setattr(postmortem, field, value)
    else:
        postmortem = Postmortem(
            title=args.title or "untitled incident",
            date=args.date or "",
            severity=args.severity or "SEV-3",
        )
    print(postmortem.to_markdown())
    return 0


def cmd_deploy(args: argparse.Namespace) -> int:
    """Exit 0 when deploys are allowed, 1 when blocked, 2 on input error."""
    try:
        moment = parse_datetime(args.now) if args.now else datetime.now()
    except ValueError as exc:
        print(f"error: bad --now value: {exc}", file=sys.stderr)
        return 2
    try:
        if args.freezes:
            with open(args.freezes) as handle:
                gate = deploy_gate_from_dict(json.load(handle))
        else:
            gate = deploy_gate_from_dict({})
    except (ValueError, KeyError) as exc:
        print(f"error: bad freeze calendar: {exc}", file=sys.stderr)
        return 2
    result = gate.check(moment)
    print(result.to_markdown())
    return 0 if result.allowed else 1


def cmd_slo(args: argparse.Namespace) -> int:
    data: dict = {}
    if args.file:
        with open(args.file) as handle:
            data = json.load(handle)
    if args.target is not None:
        data["slo_target"] = args.target / 100
    if args.error_rate is not None:
        data["observed_error_ratio"] = args.error_rate / 100
    if args.window_hours is not None:
        data["window_hours"] = args.window_hours
    if args.elapsed_hours is not None:
        data["elapsed_hours"] = args.elapsed_hours
    try:
        assessment = slo_assessment_from_dict(data)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(assessment.to_markdown())
    return 0


def cmd_pvc_usage(args: argparse.Namespace) -> int:
    try:
        with open(args.volumes) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.volumes}: {exc}", file=sys.stderr)
        return 2
    results = pvc_check_volumes(
        pvc_volumes_from_json(data), args.warning_pct, args.critical_pct
    )
    print(pvc_to_markdown(results))
    return 1 if any(r.status == "critical" for r in results) else 0


def cmd_quota_check(args: argparse.Namespace) -> int:
    try:
        with open(args.namespaces) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.namespaces}: {exc}", file=sys.stderr)
        return 2
    results = quota_check_quotas(
        quota_namespaces_from_json(data), args.threshold_pct
    )
    print(quota_to_markdown(results))
    return 1 if any(r.issues for r in results) else 0


def cmd_network_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.workloads) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.workloads}: {exc}", file=sys.stderr)
        return 2
    results = network_check_network(network_workloads_from_json(data))
    print(network_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_jobs_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.jobs) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.jobs}: {exc}", file=sys.stderr)
        return 2
    results = jobs_check_jobs(jobs_jobs_from_json(data), args.stale_hours)
    print(jobs_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_cron_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.crons) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.crons}: {exc}", file=sys.stderr)
        return 2
    results = cron_check_crons(cron_crons_from_json(data))
    print(cron_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_rbac_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.bindings) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.bindings}: {exc}", file=sys.stderr)
        return 2
    results = rbac_check_bindings(rbac_bindings_from_json(data))
    print(rbac_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_pdb_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.pdbs) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.pdbs}: {exc}", file=sys.stderr)
        return 2
    results = pdb_check_pdbs(pdb_pdbs_from_json(data))
    print(pdb_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_storageclass_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.classes) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.classes}: {exc}", file=sys.stderr)
        return 2
    results = sc_check_classes(sc_classes_from_json(data))
    print(sc_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_statefulset_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.statefulsets) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(
            f"error: cannot read {args.statefulsets}: {exc}",
            file=sys.stderr,
        )
        return 2
    results = sts_check_sets(sts_sets_from_json(data))
    print(sts_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_daemonset_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.daemonsets) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(
            f"error: cannot read {args.daemonsets}: {exc}",
            file=sys.stderr,
        )
        return 2
    results = ds_check_sets(ds_sets_from_json(data))
    print(ds_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_configmap_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.configmaps) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(
            f"error: cannot read {args.configmaps}: {exc}",
            file=sys.stderr,
        )
        return 2
    results = cm_check_maps(cm_maps_from_json(data))
    print(cm_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_priority_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.classes) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.classes}: {exc}", file=sys.stderr)
        return 2
    results = pc_check_classes(pc_classes_from_json(data))
    print(pc_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_namespace_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.namespaces) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.namespaces}: {exc}", file=sys.stderr)
        return 2
    results = ns_check_namespaces(ns_namespaces_from_json(data))
    print(ns_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_serviceaccount_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.accounts) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.accounts}: {exc}", file=sys.stderr)
        return 2
    results = sa_check_accounts(sa_accounts_from_json(data))
    print(sa_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_limitrange_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.ranges) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.ranges}: {exc}", file=sys.stderr)
        return 2
    results = lr_check_ranges(lr_ranges_from_json(data))
    print(lr_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_podsecurity_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.pods) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.pods}: {exc}", file=sys.stderr)
        return 2
    results = ps_check_pods(ps_pods_from_json(data))
    print(ps_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_endpoints_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.services) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.services}: {exc}", file=sys.stderr)
        return 2
    results = ep_check_services(ep_services_from_json(data))
    print(ep_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_topology_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.workloads) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.workloads}: {exc}", file=sys.stderr)
        return 2
    results = tp_check_workloads(tp_workloads_from_json(data))
    print(tp_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_gateway_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.routes) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.routes}: {exc}", file=sys.stderr)
        return 2
    results = gw_check_routes(gw_routes_from_json(data))
    print(gw_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_pv_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.volumes) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.volumes}: {exc}", file=sys.stderr)
        return 2
    results = pv_check_volumes(pv_volumes_from_json(data))
    print(pv_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_replicaset_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.replicasets) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.replicasets}: {exc}", file=sys.stderr)
        return 2
    results = rs_check_replicasets(rs_replicasets_from_json(data))
    print(rs_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_snapshot_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.snapshots) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.snapshots}: {exc}", file=sys.stderr)
        return 2
    results = sn_check_snapshots(sn_snapshots_from_json(data))
    print(sn_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_crd_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.crds) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.crds}: {exc}", file=sys.stderr)
        return 2
    results = crd_check_crds(crd_crds_from_json(data))
    print(crd_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_endpointslice_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.slices) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.slices}: {exc}", file=sys.stderr)
        return 2
    results = es_check_slices(es_slices_from_json(data))
    print(es_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_lease_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.leases) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.leases}: {exc}", file=sys.stderr)
        return 2
    results = lease_check_leases(lease_leases_from_json(data))
    print(lease_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_webhook_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.webhooks) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(
            f"error: cannot read {args.webhooks}: {exc}",
            file=sys.stderr,
        )
        return 2
    results = wh_check_webhooks(wh_webhooks_from_json(data))
    print(wh_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_image_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.images) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.images}: {exc}", file=sys.stderr)
        return 2
    results = image_check_images(image_images_from_json(data))
    print(image_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_tfplan_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.plan) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.plan}: {exc}", file=sys.stderr)
        return 2
    results = tfplan_check_plan(tfplan_changes_from_json(data))
    print(tfplan_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_ingress_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.ingresses) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.ingresses}: {exc}", file=sys.stderr)
        return 2
    results = ingress_check_ingresses(ingress_ingresses_from_json(data))
    print(ingress_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_autoscale_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.workloads) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.workloads}: {exc}", file=sys.stderr)
        return 2
    results = autoscale_check_autoscale(autoscale_workloads_from_json(data))
    print(autoscale_to_markdown(results))
    return 1 if any(r.verdict in ("blocked", "risky") for r in results) else 0


def cmd_replicas_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.deployments) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.deployments}: {exc}", file=sys.stderr)
        return 2
    results = replicas_check_replicas(replicas_deployments_from_json(data))
    print(replicas_to_markdown(results))
    return 1 if any(r.status in ("degraded", "down") for r in results) else 0


def cmd_nodes_health(args: argparse.Namespace) -> int:
    try:
        with open(args.nodes) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.nodes}: {exc}", file=sys.stderr)
        return 2
    results = nodes_check_nodes(nodes_nodes_from_json(data), args.overcommit_pct)
    print(nodes_to_markdown(results))
    return 1 if any(r.issues for r in results) else 0


def cmd_migrations_status(args: argparse.Namespace) -> int:
    try:
        with open(args.migrations) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.migrations}: {exc}", file=sys.stderr)
        return 2
    today = date.fromisoformat(args.today) if args.today else date.today()
    results = migrations_check_migrations(
        migrations_migrations_from_json(data), today, args.stale_days
    )
    print(migrations_to_markdown(results))
    return 1 if any(
        r.migration.status.lower() in ("pending", "failed") for r in results
    ) else 0


def cmd_releases_cadence(args: argparse.Namespace) -> int:
    try:
        with open(args.releases) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.releases}: {exc}", file=sys.stderr)
        return 2
    today = date.fromisoformat(args.today) if args.today else date.today()
    results = releases_check_releases(
        releases_releases_from_json(data), today, args.stale_days
    )
    print(releases_to_markdown(results))
    return 1 if any(r.stale for r in results) else 0


def cmd_inventory_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.hosts) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.hosts}: {exc}", file=sys.stderr)
        return 2
    today = date.fromisoformat(args.today) if args.today else date.today()
    results = inventory_check_hosts(
        inventory_hosts_from_json(data), today, args.patch_days
    )
    print(inventory_to_markdown(results))
    return 1 if any(r.issues for r in results) else 0


def cmd_pods_check(args: argparse.Namespace) -> int:
    try:
        with open(args.pods) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.pods}: {exc}", file=sys.stderr)
        return 2
    results = pods_check_pods(pods_pods_from_json(data), args.restart_threshold)
    print(pods_to_markdown(results))
    return 1 if any(r.status == "critical" for r in results) else 0


def cmd_maintenance_check(args: argparse.Namespace) -> int:
    try:
        with open(args.freezes) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.freezes}: {exc}", file=sys.stderr)
        return 2
    conflicts = maintenance_check_window(
        args.service, args.start, args.end,
        maintenance_freezes_from_json(data),
    )
    print(maintenance_to_markdown(args.service, args.start, args.end, conflicts))
    return 1 if conflicts else 0


def cmd_schedule_coverage(args: argparse.Namespace) -> int:
    try:
        with open(args.shifts) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.shifts}: {exc}", file=sys.stderr)
        return 2
    try:
        start = date.fromisoformat(args.since)
        end = date.fromisoformat(args.until)
    except ValueError as exc:
        print(f"error: bad date: {exc}", file=sys.stderr)
        return 2
    shifts = schedule_shifts_from_json(data)
    gaps = schedule_find_gaps(shifts, start, end)
    print(schedule_to_markdown(shifts, gaps, start, end))
    return 1 if gaps else 0


def cmd_vuln_triage(args: argparse.Namespace) -> int:
    try:
        with open(args.findings) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.findings}: {exc}", file=sys.stderr)
        return 2
    today = date.fromisoformat(args.today) if args.today else date.today()
    results = vuln_check_vulns(vuln_findings_from_json(data), today)
    print(vuln_to_markdown(results))
    return 1 if any(r.status in ("overdue", "unknown") for r in results) else 0


def cmd_change_check(args: argparse.Namespace) -> int:
    try:
        with open(args.changes) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.changes}: {exc}", file=sys.stderr)
        return 2
    changes = change_changes_from_json(data)
    collisions = change_find_collisions(changes)
    print(change_to_markdown(changes, collisions))
    return 1 if collisions else 0


def cmd_events_correlate(args: argparse.Namespace) -> int:
    try:
        with open(args.events) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.events}: {exc}", file=sys.stderr)
        return 2
    events = events_events_from_json(data)
    bursts = events_find_bursts(
        events, window_minutes=args.window_minutes,
        threshold=args.burst_threshold,
    )
    correlated = events_find_correlated(events, window_minutes=args.window_minutes)
    print(events_to_markdown(bursts, correlated, args.window_minutes))
    return 1 if bursts or correlated else 0


def cmd_rollback_check(args: argparse.Namespace) -> int:
    try:
        with open(args.deploys) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.deploys}: {exc}", file=sys.stderr)
        return 2
    deploys = rollback_records_from_json(data)
    issues = rollback_check_rollback(deploys)
    print(rollback_to_markdown(deploys, issues))
    return 1 if issues else 0


def cmd_secrets_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.secrets) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.secrets}: {exc}", file=sys.stderr)
        return 2
    today = date.fromisoformat(args.today) if args.today else date.today()
    results = secrets_check_secrets(
        secrets_records_from_json(data), today, due_soon_days=args.due_soon_days
    )
    issues = secrets_audit_issues(results)
    print(secrets_to_markdown(results, issues))
    return 1 if secrets_attention_needed(results) else 0


def cmd_sla_check(args: argparse.Namespace) -> int:
    try:
        with open(args.sla) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.sla}: {exc}", file=sys.stderr)
        return 2
    results = sla_check_sla(sla_records_from_json(data), args.window_days)
    print(sla_to_markdown(results, args.window_days))
    return 1 if any(not r.compliant for r in results) else 0


def cmd_dns_check(args: argparse.Namespace) -> int:
    results = dns_check_dns(args.hosts)
    print(dns_to_markdown(results))
    return 1 if any(not r.ok for r in results) else 0


def cmd_flags_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.flags) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.flags}: {exc}", file=sys.stderr)
        return 2
    today = date.fromisoformat(args.today) if args.today else date.today()
    flags = flags_from_json_fn(data)
    issues = flags_audit_flags(flags, today, stale_days=args.stale_days)
    print(flags_to_markdown(flags, issues))
    return 1 if issues else 0


def cmd_trace_analyze(args: argparse.Namespace) -> int:
    try:
        with open(args.spans) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.spans}: {exc}", file=sys.stderr)
        return 2
    spans = trace_spans_from_json(data)
    if args.trace_id:
        spans = [span for span in spans if span.trace_id == args.trace_id]
    if not spans:
        print("error: no spans found", file=sys.stderr)
        return 2
    print(trace_to_markdown(spans))
    return 1 if trace_error_spans(spans) else 0


def cmd_cert_check(args: argparse.Namespace) -> int:
    try:
        with open(args.certs) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.certs}: {exc}", file=sys.stderr)
        return 2
    today = date.fromisoformat(args.today) if args.today else date.today()
    results = cert_check_certs(
        cert_records_from_json(data),
        today,
        warn_days=args.warn_days,
        critical_days=args.critical_days,
    )
    print(cert_to_markdown(results))
    return 1 if cert_attention_needed(results) else 0


def cmd_latency_analyze(args: argparse.Namespace) -> int:
    try:
        with open(args.samples) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.samples}: {exc}", file=sys.stderr)
        return 2
    try:
        stats = latency_analyze([float(value) for value in data])
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(latency_to_markdown(stats, args.p95_threshold))
    return 1 if stats.p95 > args.p95_threshold else 0


def cmd_dora_report(args: argparse.Namespace) -> int:
    try:
        with open(args.deploys) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.deploys}: {exc}", file=sys.stderr)
        return 2
    try:
        until = date.fromisoformat(args.until) if args.until else date.today()
        start = (
            date.fromisoformat(args.since)
            if args.since
            else date.fromordinal(until.toordinal() - 27)
        )
    except ValueError as exc:
        print(f"error: bad date: {exc}", file=sys.stderr)
        return 2
    records = in_window(dora_records_from_json(data), start, until)
    print(dora_to_markdown(records, start, until))
    return 0


def cmd_service_audit(args: argparse.Namespace) -> int:
    try:
        with open(args.services) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.services}: {exc}", file=sys.stderr)
        return 2
    services = services_from_json(data)
    issues = audit_services(services)
    print(service_to_markdown(services, issues))
    return 1 if issues else 0


def cmd_health_rollup(args: argparse.Namespace) -> int:
    try:
        with open(args.checks) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.checks}: {exc}", file=sys.stderr)
        return 2
    checks = health_checks_from_json(data)
    print(health_to_markdown(checks))
    return 1 if overall_status(checks) != "up" else 0


def cmd_probe_check(args: argparse.Namespace) -> int:
    results = [
        probe_url(
            url,
            expected_status=args.expect,
            max_latency_ms=args.max_latency_ms,
            timeout=args.timeout,
        )
        for url in args.urls
    ]
    print(probe_to_markdown(results))
    return 1 if any(r.status == "fail" for r in results) else 0


def cmd_canary_analyze(args: argparse.Namespace) -> int:
    analysis = CanaryAnalysis(
        canary_error_rate=args.canary_error_rate,
        baseline_error_rate=args.baseline_error_rate,
        canary_p99_ms=args.canary_p99,
        baseline_p99_ms=args.baseline_p99,
        canary_requests=args.canary_requests,
        max_error_delta=args.max_error_delta,
        max_p99_ratio=args.max_p99_ratio,
        min_requests=args.min_requests,
    )
    print(analysis.to_markdown())
    return 0 if analysis.verdict() == "promote" else 1


def cmd_rollout_check(args: argparse.Namespace) -> int:
    try:
        with open(args.rollouts) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.rollouts}: {exc}", file=sys.stderr)
        return 2
    now = parse_datetime(args.now) if args.now else None
    results = check_rollouts(rollouts_from_json(data), now=now)
    print(rollout_to_markdown(results))
    return 1 if any(r.status != "ok" for r in results) else 0


def cmd_queue_check(args: argparse.Namespace) -> int:
    try:
        with open(args.queues) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.queues}: {exc}", file=sys.stderr)
        return 2
    results = check_queues(queue_snapshots_from_json(data))
    print(queue_to_markdown(results))
    return 1 if any(r.status == "breach" for r in results) else 0


def cmd_retention_check(args: argparse.Namespace) -> int:
    try:
        with open(args.retention) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.retention}: {exc}", file=sys.stderr)
        return 2
    results = check_retention(retention_records_from_json(data))
    print(retention_to_markdown(results))
    return 1 if any(r.status != "compliant" for r in results) else 0


def cmd_audit_diff(args: argparse.Namespace) -> int:
    try:
        with open(args.expected) as handle:
            expected = json.load(handle)
        with open(args.actual) as handle:
            actual = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read configs: {exc}", file=sys.stderr)
        return 2
    drifts = diff_configs(expected, actual)
    print(audit_to_markdown(drifts))
    return 1 if drifts else 0


def cmd_monitor_lint(args: argparse.Namespace) -> int:
    try:
        with open(args.rules) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.rules}: {exc}", file=sys.stderr)
        return 2
    rules = rules_from_json(data)
    issues = lint_rules(rules)
    print(monitor_to_markdown(rules, issues))
    return 1 if issues else 0


def cmd_deps_report(args: argparse.Namespace) -> int:
    try:
        with open(args.graph) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.graph}: {exc}", file=sys.stderr)
        return 2
    graph = graph_from_json(data)
    try:
        if args.service:
            print(graph.service_markdown(args.service))
        else:
            print(graph.full_markdown())
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


def cmd_toil_report(args: argparse.Namespace) -> int:
    try:
        with open(args.toil) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.toil}: {exc}", file=sys.stderr)
        return 2
    print(
        toil_to_markdown(
            toil_entries_from_json(data),
            capacity_minutes=args.capacity_minutes,
            min_minutes=args.threshold,
        )
    )
    return 0


def cmd_cost_report(args: argparse.Namespace) -> int:
    try:
        with open(args.costs) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.costs}: {exc}", file=sys.stderr)
        return 2
    budgets = None
    if args.budgets:
        try:
            with open(args.budgets) as handle:
                budgets = json.load(handle)
        except (OSError, ValueError) as exc:
            print(f"error: cannot read {args.budgets}: {exc}", file=sys.stderr)
            return 2
    print(
        cost_to_markdown(
            cost_records_from_json(data),
            budgets=budgets,
            month=args.month or "",
            prev_month=args.prev_month or "",
            top_n=args.top,
        )
    )
    return 0


def cmd_backup_check(args: argparse.Namespace) -> int:
    try:
        with open(args.backups) as handle:
            data = json.load(handle)
    except (OSError, ValueError) as exc:
        print(f"error: cannot read {args.backups}: {exc}", file=sys.stderr)
        return 2
    now = parse_datetime(args.now) if args.now else None
    results = check_backups(
        records_from_json(data), now=now,
        restore_max_days=args.restore_max_days,
    )
    print(to_markdown(results))
    return 0


def cmd_drill_list(args: argparse.Namespace) -> int:
    for scenario in list_scenarios():
        print(
            f"{scenario.id} - {scenario.title} "
            f"({scenario.duration_minutes} min, {scenario.blast_radius})"
        )
    return 0


def cmd_drill_show(args: argparse.Namespace) -> int:
    try:
        scenario = get_scenario(args.id)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(scenario.to_markdown())
    return 0


def cmd_drill_run(args: argparse.Namespace) -> int:
    try:
        scenario = get_scenario(args.id)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(scenario.run_sheet(run_date=args.date or ""))
    return 0


def cmd_capacity(args: argparse.Namespace) -> int:
    try:
        plan = CapacityPlan(
            current_load=args.current_load,
            capacity=args.capacity,
            growth_rate=args.growth,
            target_utilization=args.target,
            periods=args.periods,
            unit=args.unit,
        )
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(plan.to_markdown())
    return 0


def _incident_store(args: argparse.Namespace) -> IncidentStore:
    return IncidentStore(args.state)


def cmd_incident_start(args: argparse.Namespace) -> int:
    store = _incident_store(args)
    incident = store.start(
        args.title, severity=args.severity, started=args.started or ""
    )
    print(incident.to_markdown())
    return 0


def cmd_incident_status(args: argparse.Namespace) -> int:
    store = _incident_store(args)
    try:
        incident = store.get(args.id)
        now = parse_datetime(args.now) if args.now else None
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(incident.to_markdown(now))
    return 0


def cmd_incident_note(args: argparse.Namespace) -> int:
    store = _incident_store(args)
    try:
        incident = store.get(args.id)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    incident.add_note(args.message, timestamp=args.at or "")
    store.save()
    print(f"note added to {incident.id}")
    return 0


def cmd_incident_list(args: argparse.Namespace) -> int:
    store = _incident_store(args)
    open_incidents = store.list_open()
    if not open_incidents:
        print("no open incidents")
        return 0
    for incident in open_incidents:
        print(f"{incident.id} [{incident.status}] {incident.title} ({incident.severity})")
    return 0


def cmd_incident_resolve(args: argparse.Namespace) -> int:
    store = _incident_store(args)
    try:
        incident = store.get(args.id)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    incident.resolve(timestamp=args.at or "")
    store.save()
    print(incident.to_markdown())
    return 0


def cmd_incident_set_status(args: argparse.Namespace) -> int:
    store = _incident_store(args)
    try:
        incident = store.get(args.id)
        incident.set_status(args.status)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    store.save()
    print(incident.to_markdown())
    return 0


def cmd_review(args: argparse.Namespace) -> int:
    postmortems = []
    for path in args.files:
        try:
            with open(path) as handle:
                postmortems.append(postmortem_from_dict(json.load(handle)))
        except (ValueError, KeyError, OSError) as exc:
            print(f"error: {path}: {exc}", file=sys.stderr)
            return 2
    review = weekly_review_from_postmortems(postmortems, week=args.week or "")
    print(review.to_markdown())
    return 0


def cmd_oncall(args: argparse.Namespace) -> int:
    try:
        with open(args.rota) as handle:
            rota = rotation_from_dict(json.load(handle))
        moment = parse_date(args.date) if args.date else date.today()
    except (ValueError, KeyError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    try:
        print(rota.to_markdown(moment))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


def cmd_escalate(args: argparse.Namespace) -> int:
    try:
        with open(args.policy) as handle:
            book = escalation_book_from_dict(json.load(handle))
        state = book.resolve(args.severity, args.elapsed)
    except (ValueError, KeyError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(state.to_markdown())
    return 0


def cmd_comms(args: argparse.Namespace) -> int:
    if args.file:
        with open(args.file) as handle:
            page = status_page_from_dict(json.load(handle))
        for field in ("title", "severity", "next_update"):
            value = getattr(args, field)
            if value:
                setattr(page, field, value)
        if args.status:
            status = args.status.lower()
            if status not in STATUSES:
                print(
                    f"error: unknown status {args.status!r}; "
                    f"expected one of {', '.join(STATUSES)}",
                    file=sys.stderr,
                )
                return 2
            page.status = status
        if args.message:
            page.updates.append(
                StatusUpdate(
                    timestamp=args.now or "",
                    status=page.status,
                    message=args.message,
                )
            )
    else:
        page = status_page_from_dict(
            {
                "title": args.title or "untitled incident",
                "status": (args.status or "investigating"),
                "severity": args.severity or "SEV-3",
            }
        )
    print(page.to_markdown())
    return 0


def cmd_brief(args: argparse.Namespace) -> int:
    with open(args.alerts) as handle:
        alerts = json.load(handle)
    handoff = None
    if args.handoff:
        with open(args.handoff) as handle:
            handoff = handoff_from_dict(json.load(handle))
    print(brief_markdown(alerts, handoff=handoff, shift=args.shift or ""))
    return 0


def cmd_handoff(args: argparse.Namespace) -> int:
    if args.file:
        with open(args.file) as handle:
            handoff = handoff_from_dict(json.load(handle))
        for field in ("shift", "outgoing", "incoming"):
            value = getattr(args, field)
            if value:
                setattr(handoff, field, value)
    else:
        handoff = Handoff(
            shift=args.shift or "",
            outgoing=args.outgoing or "on-call",
            incoming=args.incoming or "on-call",
        )
    print(handoff.to_markdown())
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sre-toolkit", description="Small CLI utilities for on-call SRE work."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    logs = sub.add_parser("logs", help="Triage a log file.")
    logs.add_argument("file", help="Path to the log file.")
    logs.add_argument("--top", type=int, default=5, help="Top error messages to show.")
    logs.set_defaults(func=cmd_logs)

    alerts = sub.add_parser("alerts", help="Analyze alert noise.")
    alerts.add_argument(
        "file", help="Path to a JSON file containing a list of alerts."
    )
    alerts.add_argument(
        "--top", type=int, default=5, help="Top alert groups to show."
    )
    alerts.set_defaults(func=cmd_alerts)

    runbook = sub.add_parser("runbook", help="Print an incident runbook checklist.")
    runbook.add_argument(
        "--complete",
        default="",
        help="Comma-separated 1-based step numbers to mark done (e.g. --complete 1,2).",
    )
    runbook.set_defaults(func=cmd_runbook)

    handoff = sub.add_parser("handoff", help="Generate on-call handoff notes.")
    handoff.add_argument(
        "--file",
        default="",
        help="JSON file with handoff sections (shift, outgoing, incoming, "
        "open_incidents, watch_items, follow_ups, recent_changes). Without "
        "--file, prints an empty handoff template for the shift.",
    )
    handoff.add_argument("--shift", default=None, help="Shift label, e.g. 2026-10-12.")
    handoff.add_argument("--outgoing", default=None, help="Outgoing on-call.")
    handoff.add_argument("--incoming", default=None, help="Incoming on-call.")
    handoff.set_defaults(func=cmd_handoff)

    brief = sub.add_parser(
        "brief", help="Render a start-of-shift brief from alerts + last handoff."
    )
    brief.add_argument(
        "alerts", help="Path to a JSON file containing a list of alerts."
    )
    brief.add_argument(
        "--handoff",
        default="",
        help="JSON handoff file from the previous shift, for the carryover "
        "section (open incidents, watch items, follow-ups).",
    )
    brief.add_argument("--shift", default=None, help="Shift label, e.g. 2026-10-13.")
    brief.set_defaults(func=cmd_brief)

    postmortem = sub.add_parser(
        "postmortem",
        help="Generate a blameless postmortem from an incident timeline.",
    )
    postmortem.add_argument(
        "--file",
        default="",
        help="JSON file with postmortem sections (title, date, severity, "
        "summary, timeline, contributing_factors, went_well, action_items). "
        "Without --file, prints an empty postmortem template.",
    )
    postmortem.add_argument("--title", default=None, help="Incident title.")
    postmortem.add_argument("--date", default=None, help="Incident date.")
    postmortem.add_argument(
        "--severity", default=None, help="Severity, e.g. SEV-1."
    )
    postmortem.set_defaults(func=cmd_postmortem)

    slo = sub.add_parser(
        "slo", help="Assess SLO burn rate and error budget."
    )
    slo.add_argument(
        "--file",
        default="",
        help="JSON file with slo_target, observed_error_ratio (as fractions), "
        "window_hours, elapsed_hours. CLI flags override the file.",
    )
    slo.add_argument(
        "--target", type=float, default=None, help="SLO target in percent, e.g. 99.9."
    )
    slo.add_argument(
        "--error-rate",
        type=float,
        default=None,
        help="Observed error ratio in percent, e.g. 0.5.",
    )
    slo.add_argument(
        "--window-hours",
        type=float,
        default=None,
        help="Compliance window in hours (default 720).",
    )
    slo.add_argument(
        "--elapsed-hours",
        type=float,
        default=None,
        help="Hours elapsed in the window (default: the whole window).",
    )
    slo.set_defaults(func=cmd_slo)

    comms = sub.add_parser(
        "comms", help="Draft a customer-facing status page update."
    )
    comms.add_argument(
        "--file",
        default="",
        help="JSON file with title, status, severity, affected, started, "
        "resolved, updates (list of timestamp/status/message), next_update. "
        "Without --file, prints an empty status-page template.",
    )
    comms.add_argument("--title", default=None, help="Incident title.")
    comms.add_argument(
        "--status",
        default=None,
        help="Current status: investigating, identified, monitoring, resolved.",
    )
    comms.add_argument(
        "--severity", default=None, help="Severity, e.g. SEV-2."
    )
    comms.add_argument(
        "--message",
        default=None,
        help="Append a status update with this message (only with --file).",
    )
    comms.add_argument(
        "--now",
        default=None,
        help="Timestamp for the appended update (for testing).",
    )
    comms.add_argument(
        "--next-update", default=None, dest="next_update", help="Next update ETA."
    )
    comms.set_defaults(func=cmd_comms)

    deploy = sub.add_parser(
        "deploy", help="Check the change-freeze gate before deploying."
    )
    deploy.add_argument(
        "--freezes",
        default="",
        help="JSON freeze calendar: {'freezes': [{'kind': 'explicit', 'name', "
        "'start', 'end', 'reason'} | {'kind': 'weekly', 'name', 'weekday', "
        "'start_time', 'end_weekday', 'end_time', 'reason'}]}. Without it, "
        "no gates apply.",
    )
    deploy.add_argument(
        "--now",
        default=None,
        help="Evaluate at this ISO datetime instead of now (for testing).",
    )
    deploy.set_defaults(func=cmd_deploy)

    escalate = sub.add_parser(
        "escalate", help="Resolve who to page from an escalation policy."
    )
    escalate.add_argument(
        "policy",
        help="JSON escalation book: {'policies': {'SEV-1': {'levels': "
        "[{'wait_minutes': 5, 'targets': ['primary']}, ...]}}, 'default': 'SEV-2'}.",
    )
    escalate.add_argument(
        "--severity",
        default="",
        help="Incident severity, e.g. SEV-1 (default: the book's default policy).",
    )
    escalate.add_argument(
        "--elapsed",
        type=int,
        default=0,
        help="Minutes since the incident started (default 0).",
    )
    escalate.set_defaults(func=cmd_escalate)

    oncall = sub.add_parser(
        "oncall", help="Look up who's on call from a rotation."
    )
    oncall.add_argument(
        "rota",
        help="JSON rotation: {'name': 'backend', 'members': ['priya', ...], "
        "'start_date': 'YYYY-MM-DD', 'shift_days': 7}.",
    )
    oncall.add_argument(
        "--date",
        default=None,
        help="Look up this YYYY-MM-DD date instead of today.",
    )
    oncall.set_defaults(func=cmd_oncall)

    review = sub.add_parser(
        "review", help="Roll up postmortems into a weekly ops review."
    )
    review.add_argument(
        "files",
        nargs="+",
        help="Postmortem JSON files (as written for the postmortem command).",
    )
    review.add_argument(
        "--week", default=None, help="Week label, e.g. 2026-W42."
    )
    review.set_defaults(func=cmd_review)

    incident = sub.add_parser("incident", help="Track live incidents.")
    incident.add_argument(
        "--state",
        default=str(Path.home() / ".sre-toolkit-incidents.json"),
        help="JSON state file for incidents (default ~/.sre-toolkit-incidents.json).",
    )
    inc_sub = incident.add_subparsers(dest="incident_command", required=True)

    inc_start = inc_sub.add_parser("start", help="Start tracking an incident.")
    inc_start.add_argument("--title", required=True, help="Incident title.")
    inc_start.add_argument("--severity", default="SEV-3", help="e.g. SEV-2.")
    inc_start.add_argument("--started", default="", help="ISO start time (for testing).")
    inc_start.set_defaults(func=cmd_incident_start)

    inc_status = inc_sub.add_parser("status", help="Show an incident with elapsed time.")
    inc_status.add_argument("id", help="Incident id, e.g. INC-0001.")
    inc_status.add_argument("--now", default=None, help="ISO time for elapsed (testing).")
    inc_status.set_defaults(func=cmd_incident_status)

    inc_note = inc_sub.add_parser("note", help="Append a timeline note.")
    inc_note.add_argument("id", help="Incident id.")
    inc_note.add_argument("--message", required=True, help="Note text.")
    inc_note.add_argument("--at", default="", help="ISO timestamp (for testing).")
    inc_note.set_defaults(func=cmd_incident_note)

    inc_list = inc_sub.add_parser("list", help="List open incidents.")
    inc_list.set_defaults(func=cmd_incident_list)

    inc_resolve = inc_sub.add_parser("resolve", help="Resolve an incident.")
    inc_resolve.add_argument("id", help="Incident id.")
    inc_resolve.add_argument("--at", default="", help="ISO timestamp (for testing).")
    inc_resolve.set_defaults(func=cmd_incident_resolve)

    inc_set = inc_sub.add_parser("set-status", help="Change incident status.")
    inc_set.add_argument("id", help="Incident id.")
    inc_set.add_argument(
        "--status",
        required=True,
        help="open, acknowledged, mitigating, resolved.",
    )
    inc_set.set_defaults(func=cmd_incident_set_status)

    capacity = sub.add_parser(
        "capacity", help="Project load growth against capacity."
    )
    cap_forecast = capacity.add_subparsers(dest="capacity_command", required=True)
    cap_f = cap_forecast.add_parser(
        "forecast", help="Print the utilization forecast table."
    )
    cap_f.add_argument("--current-load", type=float, required=True, help="Load now.")
    cap_f.add_argument("--capacity", type=float, required=True, help="Capacity now.")
    cap_f.add_argument(
        "--growth", type=float, required=True,
        help="Growth per period as a fraction, e.g. 0.05 for 5%.",
    )
    cap_f.add_argument(
        "--target", type=float, default=0.70,
        help="Target utilization ceiling (default 0.70).",
    )
    cap_f.add_argument(
        "--periods", type=int, default=12, help="Periods to project (default 12).",
    )
    cap_f.add_argument("--unit", default="rps", help="Load unit label (default rps).")
    cap_f.set_defaults(func=cmd_capacity)

    drill = sub.add_parser("drill", help="Game-day exercise plans.")
    drill_sub = drill.add_subparsers(dest="drill_command", required=True)

    drill_list = drill_sub.add_parser("list", help="List available scenarios.")
    drill_list.set_defaults(func=cmd_drill_list)

    drill_show = drill_sub.add_parser("show", help="Show a scenario's plan.")
    drill_show.add_argument("id", help="Scenario id, e.g. db-failover.")
    drill_show.set_defaults(func=cmd_drill_show)

    drill_run = drill_sub.add_parser("run", help="Print a dated run sheet.")
    drill_run.add_argument("id", help="Scenario id.")
    drill_run.add_argument("--date", default="", help="Run date (default today).")
    drill_run.set_defaults(func=cmd_drill_run)

    backup = sub.add_parser("backup", help="Verify backup freshness.")
    backup_sub = backup.add_subparsers(dest="backup_command", required=True)

    backup_check = backup_sub.add_parser(
        "check", help="Check backups in a JSON file against cadence."
    )
    backup_check.add_argument(
        "--backups", required=True,
        help="JSON file: list of {service, last_backup, cadence_hours, last_restore_test}.",
    )
    backup_check.add_argument("--now", default=None, help="ISO time for ages (testing).")
    backup_check.add_argument(
        "--restore-max-days", type=int, default=30,
        help="Max days since a restore test (default 30).",
    )
    backup_check.set_defaults(func=cmd_backup_check)

    cost = sub.add_parser("cost", help="Attribute spend by service.")
    cost_sub = cost.add_subparsers(dest="cost_command", required=True)

    cost_report = cost_sub.add_parser(
        "report", help="Report spend from a JSON file."
    )
    cost_report.add_argument(
        "--costs", required=True,
        help="JSON file: list of {service, amount, month}.",
    )
    cost_report.add_argument(
        "--budgets", default=None,
        help="JSON file: {service: budget} mapping.",
    )
    cost_report.add_argument("--month", default=None, help="Month for MoM, e.g. 2026-10.")
    cost_report.add_argument("--prev-month", default=None, help="Previous month, e.g. 2026-09.")
    cost_report.add_argument("--top", type=int, default=5, help="Top spenders to show.")
    cost_report.set_defaults(func=cmd_cost_report)

    toil = sub.add_parser("toil", help="Track toil and automation candidates.")
    toil_sub = toil.add_subparsers(dest="toil_command", required=True)

    toil_report = toil_sub.add_parser(
        "report", help="Report toil from a JSON file."
    )
    toil_report.add_argument(
        "--toil", required=True,
        help="JSON file: list of {task, minutes, category, date}.",
    )
    toil_report.add_argument(
        "--capacity-minutes", type=float, default=0.0,
        help="Available team minutes for the toil-share calculation.",
    )
    toil_report.add_argument(
        "--threshold", type=float, default=120.0,
        help="Min minutes for an automation candidate (default 120).",
    )
    toil_report.set_defaults(func=cmd_toil_report)

    deps = sub.add_parser("deps", help="Analyze service dependencies.")
    deps_sub = deps.add_subparsers(dest="deps_command", required=True)

    deps_report = deps_sub.add_parser(
        "report", help="Blast-radius report for a graph."
    )
    deps_report.add_argument(
        "--graph", required=True,
        help="JSON file: {service: [dependencies]}.",
    )
    deps_report.add_argument(
        "--service", default=None,
        help="Focus on one service; omit for the full graph report.",
    )
    deps_report.set_defaults(func=cmd_deps_report)

    monitor = sub.add_parser("monitor", help="Lint alert rules.")
    monitor_sub = monitor.add_subparsers(dest="monitor_command", required=True)

    monitor_lint = monitor_sub.add_parser(
        "lint", help="Lint alert rules from a JSON file."
    )
    monitor_lint.add_argument(
        "--rules", required=True,
        help="JSON file: list of {name, severity, runbook, owner, enabled}.",
    )
    monitor_lint.set_defaults(func=cmd_monitor_lint)

    audit = sub.add_parser("audit", help="Detect config drift.")
    audit_sub = audit.add_subparsers(dest="audit_command", required=True)

    audit_diff = audit_sub.add_parser(
        "diff", help="Diff expected vs actual config JSON files."
    )
    audit_diff.add_argument("--expected", required=True, help="Expected config JSON.")
    audit_diff.add_argument("--actual", required=True, help="Actual config JSON.")
    audit_diff.set_defaults(func=cmd_audit_diff)

    retention = sub.add_parser("retention", help="Check log retention policy.")
    retention_sub = retention.add_subparsers(dest="retention_command", required=True)

    retention_check = retention_sub.add_parser(
        "check", help="Check retention from a JSON file."
    )
    retention_check.add_argument(
        "--retention", required=True,
        help="JSON file: list of {service, log_type, retention_days, required_days}.",
    )
    retention_check.set_defaults(func=cmd_retention_check)

    queue = sub.add_parser("queue", help="Analyze queue backlogs.")
    queue_sub = queue.add_subparsers(dest="queue_command", required=True)

    queue_check = queue_sub.add_parser(
        "check", help="Check queue backlogs from a JSON file."
    )
    queue_check.add_argument(
        "--queues", required=True,
        help="JSON file: list of {queue, depth, oldest_age_minutes, max_depth, max_age_minutes}.",
    )
    queue_check.set_defaults(func=cmd_queue_check)

    rollout = sub.add_parser("rollout", help="Check rollout progress.")
    rollout_sub = rollout.add_subparsers(dest="rollout_command", required=True)

    rollout_check = rollout_sub.add_parser(
        "check", help="Check rollouts from a JSON file."
    )
    rollout_check.add_argument(
        "--rollouts", required=True,
        help="JSON file: list of {name, service, status, started, deadline_minutes, progress_pct}.",
    )
    rollout_check.add_argument("--now", default=None, help="ISO time for ages (testing).")
    rollout_check.set_defaults(func=cmd_rollout_check)

    canary = sub.add_parser("canary", help="Analyze a canary deployment.")
    canary_sub = canary.add_subparsers(dest="canary_command", required=True)

    canary_analyze = canary_sub.add_parser(
        "analyze", help="Compare canary vs baseline and give a verdict."
    )
    canary_analyze.add_argument("--canary-error-rate", type=float, required=True,
                                help="Canary error rate as a fraction, e.g. 0.02.")
    canary_analyze.add_argument("--baseline-error-rate", type=float, required=True,
                                help="Baseline error rate as a fraction.")
    canary_analyze.add_argument("--canary-p99", type=float, required=True,
                                help="Canary p99 latency in ms.")
    canary_analyze.add_argument("--baseline-p99", type=float, required=True,
                                help="Baseline p99 latency in ms.")
    canary_analyze.add_argument("--canary-requests", type=int, required=True,
                                help="Requests observed on the canary.")
    canary_analyze.add_argument("--max-error-delta", type=float, default=0.01,
                                help="Allowed error-rate rise (default 0.01).")
    canary_analyze.add_argument("--max-p99-ratio", type=float, default=1.5,
                                help="Allowed canary/baseline p99 ratio (default 1.5).")
    canary_analyze.add_argument("--min-requests", type=int, default=100,
                                help="Min requests for a decision (default 100).")
    canary_analyze.set_defaults(func=cmd_canary_analyze)

    probe = sub.add_parser("probe", help="Probe endpoints for health.")
    probe_sub = probe.add_subparsers(dest="probe_command", required=True)

    probe_check = probe_sub.add_parser(
        "check", help="Probe one or more URLs."
    )
    probe_check.add_argument("urls", nargs="+", help="URLs to probe.")
    probe_check.add_argument("--expect", type=int, default=200,
                             help="Expected status code (default 200).")
    probe_check.add_argument("--max-latency-ms", type=float, default=1000.0,
                             help="Max latency in ms (default 1000).")
    probe_check.add_argument("--timeout", type=float, default=5.0,
                             help="Request timeout in seconds (default 5).")
    probe_check.set_defaults(func=cmd_probe_check)

    health = sub.add_parser("health", help="Roll up service health checks.")
    health_sub = health.add_subparsers(dest="health_command", required=True)

    health_rollup = health_sub.add_parser(
        "rollup", help="Roll up health checks from a JSON file."
    )
    health_rollup.add_argument(
        "--checks", required=True,
        help="JSON file: list of {service, status, latency_ms}.",
    )
    health_rollup.set_defaults(func=cmd_health_rollup)

    service = sub.add_parser("service", help="Audit the service catalog.")
    service_sub = service.add_subparsers(dest="service_command", required=True)

    service_audit = service_sub.add_parser(
        "audit", help="Audit services from a JSON file."
    )
    service_audit.add_argument(
        "--services", required=True,
        help="JSON file: list of {name, owner, tier, runbook}.",
    )
    service_audit.set_defaults(func=cmd_service_audit)

    dora = sub.add_parser("dora", help="Report DORA metrics.")
    dora_sub = dora.add_subparsers(dest="dora_command", required=True)

    dora_report = dora_sub.add_parser(
        "report", help="DORA metrics from deploy records."
    )
    dora_report.add_argument(
        "--deploys", required=True,
        help="JSON file: list of {service, timestamp, status, lead_time_hours}.",
    )
    dora_report.add_argument("--since", default=None, help="Window start, YYYY-MM-DD.")
    dora_report.add_argument("--until", default=None, help="Window end, YYYY-MM-DD.")
    dora_report.set_defaults(func=cmd_dora_report)

    latency = sub.add_parser("latency", help="Analyze latency samples.")
    latency_sub = latency.add_subparsers(dest="latency_command", required=True)

    latency_analyze = latency_sub.add_parser(
        "analyze", help="Percentiles and p95 gate from a JSON list of samples (ms)."
    )
    latency_analyze.add_argument(
        "--samples", required=True, help="JSON file: list of latencies in ms.",
    )
    latency_analyze.add_argument(
        "--p95-threshold", type=float, default=500.0,
        help="p95 SLO threshold in ms (default 500).",
    )
    latency_analyze.set_defaults(func=cmd_latency_analyze)

    cert = sub.add_parser("cert", help="Check TLS certificate expiry.")
    cert_sub = cert.add_subparsers(dest="cert_command", required=True)

    cert_check = cert_sub.add_parser(
        "check", help="Check expiry of certificates from a JSON file."
    )
    cert_check.add_argument(
        "--certs", required=True,
        help="JSON file: list of {host, expires, issuer}.",
    )
    cert_check.add_argument("--today", default=None, help="Reference date, YYYY-MM-DD.")
    cert_check.add_argument("--warn-days", type=int, default=30)
    cert_check.add_argument("--critical-days", type=int, default=7)
    cert_check.set_defaults(func=cmd_cert_check)

    trace = sub.add_parser("trace", help="Analyze distributed traces.")
    trace_sub = trace.add_subparsers(dest="trace_command", required=True)

    trace_analyze = trace_sub.add_parser(
        "analyze", help="Critical path and error spans from a JSON list of spans."
    )
    trace_analyze.add_argument(
        "--spans", required=True,
        help="JSON file: list of {trace_id, span_id, parent_id, service, "
             "operation, start_ms, duration_ms, status}.",
    )
    trace_analyze.add_argument("--trace-id", default=None, help="Filter to one trace.")
    trace_analyze.set_defaults(func=cmd_trace_analyze)

    flags = sub.add_parser("flags", help="Audit feature flags.")
    flags_sub = flags.add_subparsers(dest="flags_command", required=True)

    flags_audit = flags_sub.add_parser(
        "audit", help="Audit flags from a JSON file."
    )
    flags_audit.add_argument(
        "--flags", required=True,
        help="JSON file: list of {name, enabled, owner, last_used, created}.",
    )
    flags_audit.add_argument("--today", default=None, help="Reference date, YYYY-MM-DD.")
    flags_audit.add_argument("--stale-days", type=int, default=90)
    flags_audit.set_defaults(func=cmd_flags_audit)

    dns = sub.add_parser("dns", help="Check DNS resolution.")
    dns_sub = dns.add_subparsers(dest="dns_command", required=True)

    dns_check = dns_sub.add_parser(
        "check", help="Resolve hostnames to IPv4 addresses."
    )
    dns_check.add_argument("hosts", nargs="+", help="Hostnames to resolve.")
    dns_check.set_defaults(func=cmd_dns_check)

    sla = sub.add_parser("sla", help="Check SLA availability compliance.")
    sla_sub = sla.add_subparsers(dest="sla_command", required=True)

    sla_check = sla_sub.add_parser(
        "check", help="Availability vs SLA target from a JSON file."
    )
    sla_check.add_argument(
        "--sla", required=True,
        help="JSON file: list of {service, uptime_pct, target_pct}.",
    )
    sla_check.add_argument("--window-days", type=int, default=30)
    sla_check.set_defaults(func=cmd_sla_check)

    secrets = sub.add_parser("secrets", help="Audit secrets rotation.")
    secrets_sub = secrets.add_subparsers(dest="secrets_command", required=True)

    secrets_audit = secrets_sub.add_parser(
        "audit", help="Audit rotation metadata from a JSON file."
    )
    secrets_audit.add_argument(
        "--secrets", required=True,
        help="JSON file: list of {name, last_rotated, rotation_days, owner}.",
    )
    secrets_audit.add_argument("--today", default=None, help="Reference date, YYYY-MM-DD.")
    secrets_audit.add_argument("--due-soon-days", type=int, default=7)
    secrets_audit.set_defaults(func=cmd_secrets_audit)

    rollback = sub.add_parser("rollback", help="Check rollback readiness.")
    rollback_sub = rollback.add_subparsers(dest="rollback_command", required=True)

    rollback_check = rollback_sub.add_parser(
        "check", help="Check deploys for rollback readiness from a JSON file."
    )
    rollback_check.add_argument(
        "--deploys", required=True,
        help="JSON file: list of {service, version, previous_version, "
             "rollback_runbook, rollback_tested}.",
    )
    rollback_check.set_defaults(func=cmd_rollback_check)

    events = sub.add_parser("events", help="Correlate events.")
    events_sub = events.add_subparsers(dest="events_command", required=True)

    events_correlate = events_sub.add_parser(
        "correlate", help="Find bursts and correlated windows from a JSON file."
    )
    events_correlate.add_argument(
        "--events", required=True,
        help="JSON file: list of {service, timestamp, severity, message}.",
    )
    events_correlate.add_argument("--window-minutes", type=int, default=15)
    events_correlate.add_argument("--burst-threshold", type=int, default=5)
    events_correlate.set_defaults(func=cmd_events_correlate)

    change = sub.add_parser("change", help="Check change collisions.")
    change_sub = change.add_subparsers(dest="change_command", required=True)

    change_check = change_sub.add_parser(
        "check", help="Find overlapping changes from a JSON file."
    )
    change_check.add_argument(
        "--changes", required=True,
        help="JSON file: list of {id, service, start, end, owner}.",
    )
    change_check.set_defaults(func=cmd_change_check)

    vuln = sub.add_parser("vuln", help="Triage vulnerability findings.")
    vuln_sub = vuln.add_subparsers(dest="vuln_command", required=True)

    vuln_triage = vuln_sub.add_parser(
        "triage", help="Triage findings against severity SLAs from a JSON file."
    )
    vuln_triage.add_argument(
        "--findings", required=True,
        help="JSON file: list of {id, severity, service, discovered, sla_days}.",
    )
    vuln_triage.add_argument("--today", default=None, help="Reference date, YYYY-MM-DD.")
    vuln_triage.set_defaults(func=cmd_vuln_triage)

    schedule = sub.add_parser("schedule", help="Check on-call coverage.")
    schedule_sub = schedule.add_subparsers(dest="schedule_command", required=True)

    schedule_coverage = schedule_sub.add_parser(
        "coverage", help="Find uncovered days from a JSON list of shifts."
    )
    schedule_coverage.add_argument(
        "--shifts", required=True,
        help="JSON file: list of {person, start, end}.",
    )
    schedule_coverage.add_argument("--since", required=True, help="Range start, YYYY-MM-DD.")
    schedule_coverage.add_argument("--until", required=True, help="Range end, YYYY-MM-DD.")
    schedule_coverage.set_defaults(func=cmd_schedule_coverage)

    maintenance = sub.add_parser("maintenance", help="Check maintenance windows.")
    maintenance_sub = maintenance.add_subparsers(dest="maintenance_command", required=True)

    maintenance_check = maintenance_sub.add_parser(
        "check", help="Check a window against freeze windows from a JSON file."
    )
    maintenance_check.add_argument("--service", required=True)
    maintenance_check.add_argument("--start", required=True, help="Window start, ISO datetime.")
    maintenance_check.add_argument("--end", required=True, help="Window end, ISO datetime.")
    maintenance_check.add_argument(
        "--freezes", required=True,
        help="JSON file: list of {name, start, end, reason}.",
    )
    maintenance_check.set_defaults(func=cmd_maintenance_check)

    pods = sub.add_parser("pods", help="Check pod restarts.")
    pods_sub = pods.add_subparsers(dest="pods_command", required=True)

    pods_check = pods_sub.add_parser(
        "check", help="Flag crash-looping pods from a JSON file."
    )
    pods_check.add_argument(
        "--pods", required=True,
        help="JSON file: list of {name, namespace, restarts, age_hours}.",
    )
    pods_check.add_argument("--restart-threshold", type=int, default=5)
    pods_check.set_defaults(func=cmd_pods_check)

    inventory = sub.add_parser("inventory", help="Audit host inventory.")
    inventory_sub = inventory.add_subparsers(dest="inventory_command", required=True)

    inventory_audit = inventory_sub.add_parser(
        "audit", help="Audit hosts from a JSON file."
    )
    inventory_audit.add_argument(
        "--hosts", required=True,
        help="JSON file: list of {name, owner, environment, patched, last_patched}.",
    )
    inventory_audit.add_argument("--today", default=None, help="Reference date, YYYY-MM-DD.")
    inventory_audit.add_argument("--patch-days", type=int, default=30)
    inventory_audit.set_defaults(func=cmd_inventory_audit)

    releases = sub.add_parser("releases", help="Check release cadence.")
    releases_sub = releases.add_subparsers(dest="releases_command", required=True)

    releases_cadence = releases_sub.add_parser(
        "cadence", help="Report days since the last release per service."
    )
    releases_cadence.add_argument(
        "--releases", required=True,
        help="JSON file: list of {version, service, date}.",
    )
    releases_cadence.add_argument("--today", default=None, help="Reference date, YYYY-MM-DD.")
    releases_cadence.add_argument("--stale-days", type=int, default=30)
    releases_cadence.set_defaults(func=cmd_releases_cadence)

    migrations = sub.add_parser("migrations", help="Check migration status.")
    migrations_sub = migrations.add_subparsers(dest="migrations_command", required=True)

    migrations_status = migrations_sub.add_parser(
        "status", help="Report pending, failed, and stale migrations."
    )
    migrations_status.add_argument(
        "--migrations", required=True,
        help="JSON file: list of {id, service, status, created, applied_at}.",
    )
    migrations_status.add_argument("--today", default=None, help="Reference date, YYYY-MM-DD.")
    migrations_status.add_argument("--stale-days", type=int, default=14)
    migrations_status.set_defaults(func=cmd_migrations_status)

    nodes = sub.add_parser("nodes", help="Check cluster node health.")
    nodes_sub = nodes.add_subparsers(dest="nodes_command", required=True)

    nodes_health = nodes_sub.add_parser(
        "health", help="Flag not-ready and over-committed nodes from a JSON file."
    )
    nodes_health.add_argument(
        "--nodes", required=True,
        help="JSON file: list of {name, status, cpu_capacity, cpu_requested, memory_capacity, memory_requested}.",
    )
    nodes_health.add_argument("--overcommit-pct", type=float, default=100.0)
    nodes_health.set_defaults(func=cmd_nodes_health)

    replicas = sub.add_parser("replicas", help="Audit replica counts.")
    replicas_sub = replicas.add_subparsers(dest="replicas_command", required=True)

    replicas_audit = replicas_sub.add_parser(
        "audit", help="Flag under-replicated deployments from a JSON file."
    )
    replicas_audit.add_argument(
        "--deployments", required=True,
        help="JSON file: list of {name, namespace, desired, ready}.",
    )
    replicas_audit.set_defaults(func=cmd_replicas_audit)

    quota = sub.add_parser("quota", help="Check namespace resource quotas.")
    quota_sub = quota.add_subparsers(dest="quota_command", required=True)

    quota_check = quota_sub.add_parser(
        "check", help="Flag namespaces near their quotas from a JSON file."
    )
    quota_check.add_argument(
        "--namespaces", required=True,
        help="JSON file: list of {name, cpu_limit, cpu_used, memory_limit, memory_used}.",
    )
    quota_check.add_argument("--threshold-pct", type=float, default=90.0)
    quota_check.set_defaults(func=cmd_quota_check)

    pvc = sub.add_parser("pvc", help="Check persistent volume usage.")
    pvc_sub = pvc.add_subparsers(dest="pvc_command", required=True)

    pvc_usage = pvc_sub.add_parser(
        "usage", help="Flag near-full volumes from a JSON file."
    )
    pvc_usage.add_argument(
        "--volumes", required=True,
        help="JSON file: list of {name, namespace, capacity_gi, used_gi}.",
    )
    pvc_usage.add_argument("--warning-pct", type=float, default=80.0)
    pvc_usage.add_argument("--critical-pct", type=float, default=95.0)
    pvc_usage.set_defaults(func=cmd_pvc_usage)

    network = sub.add_parser("network", help="Audit NetworkPolicies.")
    network_sub = network.add_subparsers(dest="network_command", required=True)

    network_audit = network_sub.add_parser(
        "audit", help="Flag unsegmented workloads from a JSON file."
    )
    network_audit.add_argument(
        "--workloads",
        required=True,
        help="JSON file: list of {namespace, workload, pod_selector, "
        "has_policy, ingress, egress, default_deny, owner}.",
    )
    network_audit.set_defaults(func=cmd_network_audit)

    autoscale = sub.add_parser("autoscale", help="Audit HPA configuration.")
    autoscale_sub = autoscale.add_subparsers(dest="autoscale_command", required=True)

    autoscale_audit = autoscale_sub.add_parser(
        "audit", help="Flag workloads that cannot scale from a JSON file."
    )
    autoscale_audit.add_argument(
        "--workloads",
        required=True,
        help="JSON file: list of {deployment, namespace, has_hpa, "
        "min_replicas, max_replicas, current_replicas, target_cpu_pct, "
        "current_cpu_pct, metric, owner}.",
    )
    autoscale_audit.set_defaults(func=cmd_autoscale_audit)

    ingress = sub.add_parser("ingress", help="Audit ingress routes.")
    ingress_sub = ingress.add_subparsers(dest="ingress_command", required=True)

    ingress_audit = ingress_sub.add_parser(
        "audit", help="Flag exposed or misrouted ingresses from a JSON file."
    )
    ingress_audit.add_argument(
        "--ingresses",
        required=True,
        help="JSON file: list of {name, namespace, host, service, tls, owner}.",
    )
    ingress_audit.set_defaults(func=cmd_ingress_audit)

    jobs = sub.add_parser("jobs", help="Audit CronJobs.")
    jobs_sub = jobs.add_subparsers(dest="jobs_command", required=True)

    jobs_audit = jobs_sub.add_parser(
        "audit", help="Flag broken or stale CronJobs from a JSON file."
    )
    jobs_audit.add_argument(
        "--jobs",
        required=True,
        help="JSON file: list of {name, namespace, schedule, "
        "last_success_hours_ago, failed_runs, suspended, owner}.",
    )
    jobs_audit.add_argument("--stale-hours", type=float, default=24.0)
    jobs_audit.set_defaults(func=cmd_jobs_audit)

    tfplan = sub.add_parser("tfplan", help="Audit a Terraform plan.")
    tfplan_sub = tfplan.add_subparsers(dest="tfplan_command", required=True)

    tfplan_audit = tfplan_sub.add_parser(
        "audit", help="Flag risky or blocked changes from a Terraform plan JSON file."
    )
    tfplan_audit.add_argument(
        "--plan",
        required=True,
        help="JSON file: list of {address, type, action, owner, approved}.",
    )
    tfplan_audit.set_defaults(func=cmd_tfplan_audit)

    image = sub.add_parser("image", help="Audit container images.")
    image_sub = image.add_subparsers(dest="image_command", required=True)

    image_audit = image_sub.add_parser(
        "audit", help="Flag risky or blocked images from a JSON file."
    )
    image_audit.add_argument(
        "--images",
        required=True,
        help="JSON file: list of {image, tag, digest_pinned, "
        "age_days, owner}.",
    )
    image_audit.set_defaults(func=cmd_image_audit)

    cron = sub.add_parser("cron", help="Audit cron schedules.")
    cron_sub = cron.add_subparsers(dest="cron_command", required=True)

    cron_audit = cron_sub.add_parser(
        "audit", help="Flag invalid or risky cron schedules from a JSON file."
    )
    cron_audit.add_argument(
        "--crons",
        required=True,
        help="JSON file: list of {name, namespace, schedule, owner}.",
    )
    cron_audit.set_defaults(func=cmd_cron_audit)

    rbac = sub.add_parser("rbac", help="Audit RBAC bindings.")
    rbac_sub = rbac.add_subparsers(dest="rbac_command", required=True)

    rbac_audit = rbac_sub.add_parser(
        "audit",
        help="Flag cluster-admin or wildcard RBAC bindings from a JSON file.",
    )
    rbac_audit.add_argument(
        "--bindings",
        required=True,
        help="JSON file: list of {name, namespace, subject_kind, "
        "subject_name, role, verbs, resources, owner}.",
    )
    rbac_audit.set_defaults(func=cmd_rbac_audit)

    pdb = sub.add_parser("pdb", help="Audit PodDisruptionBudgets.")
    pdb_sub = pdb.add_subparsers(dest="pdb_command", required=True)

    pdb_audit = pdb_sub.add_parser(
        "audit", help="Flag drain-blocking PDBs from a JSON file."
    )
    pdb_audit.add_argument(
        "--pdbs",
        required=True,
        help="JSON file: list of {name, namespace, min_available, "
        "max_unavailable, disruptions_allowed, replicas, owner}.",
    )
    pdb_audit.set_defaults(func=cmd_pdb_audit)

    sc = sub.add_parser("storageclass", help="Audit StorageClasses.")
    sc_sub = sc.add_subparsers(dest="sc_command", required=True)

    sc_audit = sc_sub.add_parser(
        "audit", help="Flag risky StorageClasses from a JSON file."
    )
    sc_audit.add_argument(
        "--classes",
        required=True,
        help="JSON file: list of {name, provisioner, reclaim_policy, "
        "is_default, owner}.",
    )
    sc_audit.set_defaults(func=cmd_storageclass_audit)

    sts = sub.add_parser("statefulset", help="Audit StatefulSets.")
    sts_sub = sts.add_subparsers(dest="sts_command", required=True)

    sts_audit = sts_sub.add_parser(
        "audit", help="Flag risky StatefulSets from a JSON file."
    )
    sts_audit.add_argument(
        "--statefulsets",
        required=True,
        help="JSON file: list of {name, namespace, replicas, "
        "ready_replicas, service_name, volume_claim_templates, "
        "update_strategy, pod_management_policy, owner}.",
    )
    sts_audit.set_defaults(func=cmd_statefulset_audit)

    ds = sub.add_parser("daemonset", help="Audit DaemonSets.")
    ds_sub = ds.add_subparsers(dest="ds_command", required=True)

    ds_audit = ds_sub.add_parser(
        "audit", help="Flag risky DaemonSets from a JSON file."
    )
    ds_audit.add_argument(
        "--daemonsets",
        required=True,
        help="JSON file: list of {name, namespace, desired, "
        "ready, misscheduled, update_strategy, owner}.",
    )
    ds_audit.set_defaults(func=cmd_daemonset_audit)

    cm = sub.add_parser("configmap", help="Audit ConfigMaps.")
    cm_sub = cm.add_subparsers(dest="cm_command", required=True)

    cm_audit = cm_sub.add_parser(
        "audit", help="Flag risky ConfigMaps from a JSON file."
    )
    cm_audit.add_argument(
        "--configmaps",
        required=True,
        help="JSON file: list of {name, namespace, keys, "
        "empty_keys, size_kb, owner}.",
    )
    cm_audit.set_defaults(func=cmd_configmap_audit)

    wh = sub.add_parser("webhook", help="Audit admission webhooks.")
    wh_sub = wh.add_subparsers(dest="wh_command", required=True)

    wh_audit = wh_sub.add_parser(
        "audit", help="Flag risky admission webhooks from a JSON file."
    )
    wh_audit.add_argument(
        "--webhooks",
        required=True,
        help="JSON file: list of {name, kind, failure_policy, "
        "timeout_seconds, ca_bundle, namespace_selector, owner}.",
    )
    wh_audit.set_defaults(func=cmd_webhook_audit)

    pc = sub.add_parser("priority", help="Audit PriorityClasses.")
    pc_sub = pc.add_subparsers(dest="pc_command", required=True)

    pc_audit = pc_sub.add_parser(
        "audit", help="Flag invalid PriorityClasses from a JSON file."
    )
    pc_audit.add_argument(
        "--classes",
        required=True,
        help="JSON file: list of {name, value, global_default, owner}.",
    )
    pc_audit.set_defaults(func=cmd_priority_audit)

    ns = sub.add_parser("namespace", help="Audit namespaces.")
    ns_sub = ns.add_subparsers(dest="ns_command", required=True)

    ns_audit = ns_sub.add_parser(
        "audit", help="Flag unguarded namespaces from a JSON file."
    )
    ns_audit.add_argument(
        "--namespaces",
        required=True,
        help="JSON file: list of {name, has_resource_quota, "
        "has_limit_range, has_network_policy, owner}.",
    )
    ns_audit.set_defaults(func=cmd_namespace_audit)

    sa = sub.add_parser("serviceaccount", help="Audit service accounts.")
    sa_sub = sa.add_subparsers(dest="sa_command", required=True)

    sa_audit = sa_sub.add_parser(
        "audit", help="Flag risky service accounts from a JSON file."
    )
    sa_audit.add_argument(
        "--accounts",
        required=True,
        help="JSON file: list of {name, namespace, is_default, "
        "automount_token, cluster_roles, owner}.",
    )
    sa_audit.set_defaults(func=cmd_serviceaccount_audit)

    lr = sub.add_parser("limitrange", help="Audit LimitRanges.")
    lr_sub = lr.add_subparsers(dest="lr_command", required=True)

    lr_audit = lr_sub.add_parser(
        "audit", help="Flag risky LimitRanges from a JSON file."
    )
    lr_audit.add_argument(
        "--ranges",
        required=True,
        help="JSON file: list of {name, namespace, has_default_cpu, "
        "has_default_memory, has_max_cpu, has_max_memory, owner}.",
    )
    lr_audit.set_defaults(func=cmd_limitrange_audit)

    ps = sub.add_parser("podsecurity", help="Audit pod security contexts.")
    ps_sub = ps.add_subparsers(dest="ps_command", required=True)

    ps_audit = ps_sub.add_parser(
        "audit", help="Flag risky pod security contexts from a JSON file."
    )
    ps_audit.add_argument(
        "--pods",
        required=True,
        help="JSON file: list of {name, namespace, privileged, "
        "host_network, host_pid, run_as_root, "
        "allow_privilege_escalation, read_only_root_filesystem, owner}.",
    )
    ps_audit.set_defaults(func=cmd_podsecurity_audit)

    ep = sub.add_parser("endpoints", help="Audit service endpoints.")
    ep_sub = ep.add_subparsers(dest="ep_command", required=True)

    ep_audit = ep_sub.add_parser(
        "audit", help="Flag risky service endpoints from a JSON file."
    )
    ep_audit.add_argument(
        "--services",
        required=True,
        help="JSON file: list of {name, namespace, ready_endpoints, "
        "total_endpoints, owner}.",
    )
    ep_audit.set_defaults(func=cmd_endpoints_audit)

    tp = sub.add_parser("topology", help="Audit workload topology spread.")
    tp_sub = tp.add_subparsers(dest="tp_command", required=True)

    tp_audit = tp_sub.add_parser(
        "audit", help="Flag risky workload topology spread from a JSON file."
    )
    tp_audit.add_argument(
        "--workloads",
        required=True,
        help="JSON file: list of {name, namespace, replicas, "
        "zones, max_skew, owner}.",
    )
    tp_audit.set_defaults(func=cmd_topology_audit)

    gw = sub.add_parser("gateway", help="Audit Gateway API routes.")
    gw_sub = gw.add_subparsers(dest="gw_command", required=True)

    gw_audit = gw_sub.add_parser(
        "audit", help="Flag risky Gateway API routes from a JSON file."
    )
    gw_audit.add_argument(
        "--routes",
        required=True,
        help="JSON file: list of {name, namespace, parent, "
        "backend, tls, hostname, owner}.",
    )
    gw_audit.set_defaults(func=cmd_gateway_audit)

    pv = sub.add_parser("pv", help="Audit PersistentVolumes.")
    pv_sub = pv.add_subparsers(dest="pv_command", required=True)

    pv_audit = pv_sub.add_parser(
        "audit", help="Flag risky PersistentVolumes from a JSON file."
    )
    pv_audit.add_argument(
        "--volumes",
        required=True,
        help="JSON file: list of {name, capacity_gi, phase, "
        "reclaim, storage_class, claim, owner}.",
    )
    pv_audit.set_defaults(func=cmd_pv_audit)

    rs = sub.add_parser("replicaset", help="Audit ReplicaSets.")
    rs_sub = rs.add_subparsers(dest="rs_command", required=True)

    rs_audit = rs_sub.add_parser(
        "audit", help="Flag risky ReplicaSets from a JSON file."
    )
    rs_audit.add_argument(
        "--replicasets",
        required=True,
        help="JSON file: list of {name, namespace, desired, "
        "available, ready, owner, revision, latest_revision}.",
    )
    rs_audit.set_defaults(func=cmd_replicaset_audit)

    sn = sub.add_parser("snapshot", help="Audit VolumeSnapshots.")
    sn_sub = sn.add_subparsers(dest="sn_command", required=True)

    sn_audit = sn_sub.add_parser(
        "audit", help="Flag risky VolumeSnapshots from a JSON file."
    )
    sn_audit.add_argument(
        "--snapshots",
        required=True,
        help="JSON file: list of {name, namespace, ready_to_use, "
        "source_pvc, snapshot_class, age_days, owner}.",
    )
    sn_audit.set_defaults(func=cmd_snapshot_audit)

    crd = sub.add_parser("crd", help="Audit CustomResourceDefinitions.")
    crd_sub = crd.add_subparsers(dest="crd_command", required=True)

    crd_audit = crd_sub.add_parser(
        "audit", help="Flag risky CustomResourceDefinitions from a JSON file."
    )
    crd_audit.add_argument(
        "--crds",
        required=True,
        help="JSON file: list of {name, versions_served, "
        "has_storage_version, has_schema, deprecated_served, owner}.",
    )
    crd_audit.set_defaults(func=cmd_crd_audit)

    endpointslice = sub.add_parser(
        "endpointslice", help="Audit EndpointSlices."
    )
    endpointslice_sub = endpointslice.add_subparsers(
        dest="endpointslice_command", required=True
    )

    endpointslice_audit = endpointslice_sub.add_parser(
        "audit", help="Flag risky EndpointSlices from a JSON file."
    )
    endpointslice_audit.add_argument(
        "--slices",
        required=True,
        help="JSON file: list of {name, service, endpoints, "
        "ready, orphaned, owner}.",
    )
    endpointslice_audit.set_defaults(func=cmd_endpointslice_audit)

    lease = sub.add_parser("lease", help="Audit leader-election Leases.")
    lease_sub = lease.add_subparsers(dest="lease_command", required=True)

    lease_audit = lease_sub.add_parser(
        "audit", help="Flag risky Leases from a JSON file."
    )
    lease_audit.add_argument(
        "--leases",
        required=True,
        help="JSON file: list of {name, namespace, holder, "
        "lease_duration_seconds, renew_age_seconds, transitions, owner}.",
    )
    lease_audit.set_defaults(func=cmd_lease_audit)
    return parser



def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
