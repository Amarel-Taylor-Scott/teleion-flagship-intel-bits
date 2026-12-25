#!/usr/bin/env python3
"""Grid-governed, zero-hardcoded-scalars Preference-Aware Multi-Layer Router.

Routes a problem or query across a shared capability graph (deterministic tools,
micro models, intermediary models, frontier models, human gates) using a strictly
isolated per-tenant preference overlay (`tenant_profile`).

Architectural invariants:
  - Zero hardcoded operational magic scalars (enforced by ZeroHardcodedValuesAstGate).
  - Domain-agnostic computational primitives only (enforced by DomainAgnosticNamingGate).
  - Strict tenant boundary: shared nodes carry only universal capability attributes
    and typed edges (`solves`, `escalates_to`, `fallback_for`, `fails_when`,
    `verified_by`, `improves_on`); per-user preferences and learned weights live
    exclusively inside the private tenant overlay passed at routing time.
  - Analog confidence scoring (0..100, default usable floor from `routing_grid.json`)
    with explicit escalation chains when a layer falls below threshold.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class RouterCell:
    values: dict[str, Any]
    layer_order: list[str]
    cost_band_rank: dict[str, int]
    latency_band_rank: dict[str, int]
    default_profiles: dict[str, dict[str, Any]]
    grid_id: str

    def get_int(self, key: str) -> int:
        return int(self.values[key])


def load_router_cell(grid_path: Path) -> RouterCell:
    raw = json.loads(grid_path.read_text(encoding='utf-8'))
    axes = raw['axes']
    active = raw['active_cell']
    clamped: dict[str, Any] = {}
    for name, spec in axes.items():
        val = active.get(name, spec['default'])
        if spec['kind'] == 'integer_range':
            clamped[name] = max(int(spec['low']), min(int(spec['high']), int(val)))
        else:
            clamped[name] = val
    return RouterCell(
        values=clamped,
        layer_order=list(raw.get('layer_order', [])),
        cost_band_rank={str(k): int(v) for k, v in (raw.get('cost_band_rank') or {}).items()},
        latency_band_rank={str(k): int(v) for k, v in (raw.get('latency_band_rank') or {}).items()},
        default_profiles=dict(raw.get('default_tenant_profiles', {})),
        grid_id=str(raw.get('grid_id', 'unknown-router-grid')),
    )


def _rank_or_max(mapping: dict[str, int], key: str) -> int:
    if key in mapping:
        return mapping[key]
    return max(mapping.values()) if mapping else 0


def score_candidate(
    node: dict[str, Any],
    problem_id: str,
    active_conditions: set[str],
    tenant_profile: dict[str, Any],
    cell: RouterCell,
) -> dict[str, Any]:
    """Score one candidate node (0..score_ceiling) against a private tenant preference overlay."""
    attrs = dict(node.get('attributes') or {})
    conns = list(node.get('connections') or [])
    base_level = int(node.get('level', cell.get_int('usable_confidence_floor')))
    score = base_level
    reasons: list[str] = [f'base_level={base_level}']

    max_cost = _rank_or_max(cell.cost_band_rank, str(tenant_profile.get('max_cost_band', 'standard')))
    node_cost = _rank_or_max(cell.cost_band_rank, str(attrs.get('cost_band', 'standard')))
    if node_cost > max_cost:
        return {
            'id': node['id'],
            'title': node.get('title', ''),
            'execution_layer': attrs.get('execution_layer', 'unknown'),
            'eligible': False,
            'score': 0,
            'reasons': [f'exceeds_tenant_cost_band:{attrs.get("cost_band")}'],
        }

    max_lat = _rank_or_max(cell.latency_band_rank, str(tenant_profile.get('max_latency_band', 'multi_second')))
    node_lat = _rank_or_max(cell.latency_band_rank, str(attrs.get('latency_band', 'sub_1s')))
    if node_lat > max_lat:
        return {
            'id': node['id'],
            'title': node.get('title', ''),
            'execution_layer': attrs.get('execution_layer', 'unknown'),
            'eligible': False,
            'score': 0,
            'reasons': [f'exceeds_tenant_latency_band:{attrs.get("latency_band")}'],
        }

    if bool(tenant_profile.get('require_offline', False)) and not bool(attrs.get('offline_capable', False)):
        score -= cell.get_int('offline_mismatch_penalty')
        reasons.append('offline_required_mismatch')

    if bool(tenant_profile.get('prefer_deterministic_first', True)) and attrs.get('determinism') == 'pure_deterministic':
        score += cell.get_int('deterministic_bonus')
        reasons.append('pure_deterministic_bonus')

    if any(c.get('kind') == 'solves' and c.get('to') == problem_id for c in conns):
        score += cell.get_int('solves_bonus')
        reasons.append('direct_solves_edge')

    if any(c.get('kind') == 'verified_by' for c in conns):
        score += cell.get_int('verified_bonus')
        reasons.append('verified_by_evidence')

    for c in conns:
        if c.get('kind') == 'fails_when' and str(c.get('to') or '') in active_conditions:
            reasons.append(f'active_failure_boundary:{c.get("to")}')

    node_axes = set(attrs.get('preference_axes') or [])
    wanted_axes = set(tenant_profile.get('priority_axes') or [])
    matched_axes = sorted(node_axes & wanted_axes)
    if matched_axes:
        score += len(matched_axes) * cell.get_int('preference_axis_bonus')
        reasons.append(f'matched_axes={",".join(matched_axes)}')

    learned = dict(tenant_profile.get('learned_node_boosts') or {})
    if node['id'] in learned:
        delta = int(learned[node['id']])
        score += delta
        reasons.append(f'tenant_learned_delta={delta}')

    ceiling = cell.get_int('score_ceiling')
    score = min(ceiling, score)
    active_fails = sum(
        1 for c in conns if c.get('kind') == 'fails_when' and str(c.get('to') or '') in active_conditions
    )
    if active_fails > 0:
        score -= active_fails * cell.get_int('failure_penalty')
    clamped_score = max(0, min(ceiling, score))
    return {
        'id': node['id'],
        'title': node.get('title', ''),
        'execution_layer': str(attrs.get('execution_layer', 'deterministic_tool')),
        'cost_band': str(attrs.get('cost_band', 'zero_dollar')),
        'latency_band': str(attrs.get('latency_band', 'sub_10ms')),
        'eligible': clamped_score > 0,
        'score': clamped_score,
        'reasons': reasons,
    }


def trace_escalation_chain(
    start_id: str,
    nodes_by_id: dict[str, dict[str, Any]],
    cell: RouterCell,
) -> list[str]:
    """Walk explicit `escalates_to` edges up to `max_escalation_hops` without cycles."""
    chain = [start_id]
    seen = {start_id}
    cur = start_id
    max_hops = cell.get_int('max_escalation_hops')
    hops = 0
    while hops < max_hops:
        node = nodes_by_id.get(cur)
        if not node:
            break
        nxt = ''
        for c in node.get('connections') or []:
            if c.get('kind') == 'escalates_to' and str(c.get('to') or '') in nodes_by_id:
                cand = str(c['to'])
                if cand not in seen:
                    nxt = cand
                    break
        if not nxt:
            break
        chain.append(nxt)
        seen.add(nxt)
        cur = nxt
        hops += 1
    return chain


def route_problem(
    problem_id: str,
    graph_nodes: list[dict[str, Any]],
    tenant_profile: dict[str, Any],
    cell: RouterCell,
    active_conditions: set[str] | None = None,
) -> dict[str, Any]:
    """Produce a deterministic, preference-aware multi-layer routing plan."""
    conds = set(active_conditions or set())
    nodes_by_id = {str(n['id']): n for n in graph_nodes if n.get('id')}
    floor = int(tenant_profile.get('usable_confidence_floor', cell.get_int('usable_confidence_floor')))
    layer_rank = {name: i for i, name in enumerate(cell.layer_order)}

    scored = [
        score_candidate(n, problem_id, conds, tenant_profile, cell)
        for n in graph_nodes
        if n.get('id') != problem_id
    ]
    eligible = [s for s in scored if s['eligible']]
    eligible.sort(
        key=lambda s: (
            -int(s['score']),
            layer_rank.get(s['execution_layer'], len(layer_rank)),
            s['id'],
        )
    )
    top_n = eligible[: cell.get_int('max_candidates_returned')]
    selected = top_n[0] if top_n else None
    escalation = trace_escalation_chain(selected['id'], nodes_by_id, cell) if selected else []
    needs_escalation = (selected is None) or (int(selected['score']) < floor)

    return {
        'grid_id': cell.grid_id,
        'problem_id': problem_id,
        'tenant_scope': str(tenant_profile.get('tenant_scope', 'private_overlay_only')),
        'usable_confidence_floor': floor,
        'selected_primary': selected,
        'needs_escalation': needs_escalation,
        'escalation_chain': escalation,
        'ranked_candidates': top_n,
    }
