#!/usr/bin/env python3
"""Automated conformance and routing tests for routing_engine."""
from __future__ import annotations

import ast
import json
from pathlib import Path

import preference_router as pr

ROOT = Path(__file__).resolve().parent
ROUTER_PY = ROOT / 'preference_router.py'
GRID_JSON = ROOT / 'routing_grid.json'
SCHEMA_JSONL = ROOT / 'routing_schema_meanings.jsonl'

ALLOWED_NUMERIC_IDENTITIES = {0, 1, -1, 0.0, 1.0}
FORBIDDEN_INDUSTRY = ('realestate', 'mortgage', 'fintech', 'hospitality', 'ecommerce')


def test_zero_hardcoded_values_ast_gate() -> None:
    tree = ast.parse(ROUTER_PY.read_text(encoding='utf-8'))
    bad = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            if node.value not in ALLOWED_NUMERIC_IDENTITIES:
                bad.append((getattr(node, 'lineno', 0), node.value))
    assert not bad, f'Hardcoded magic numbers in preference_router.py: {bad}'


def test_domain_agnostic_naming_gate() -> None:
    for p in (ROUTER_PY, GRID_JSON, SCHEMA_JSONL):
        for tok in FORBIDDEN_INDUSTRY:
            assert tok not in p.name.lower(), f'Industry token in {p.name}'
    tree = ast.parse(ROUTER_PY.read_text(encoding='utf-8'))
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            for tok in FORBIDDEN_INDUSTRY:
                assert tok not in node.name.lower(), f'Industry token in symbol {node.name}'


def test_schema_proposal_valid_jsonl() -> None:
    rows = [json.loads(l) for l in SCHEMA_JSONL.read_text(encoding='utf-8').splitlines() if l.strip()]
    assert len(rows) == 13
    for r in rows:
        assert r['what'] in ('connection_kind', 'attribute')
        assert r['name'] and r['meaning']


def test_multilayer_routing_and_tenant_preferences() -> None:
    cell = pr.load_router_cell(GRID_JSON)
    graph = [
        {
            'id': 'node:det-lookup',
            'title': 'Deterministic SQLite FTS5 + Rule Lookup',
            'level': 72,
            'attributes': {
                'execution_layer': 'deterministic_tool',
                'determinism': 'pure_deterministic',
                'cost_band': 'zero_dollar',
                'latency_band': 'sub_10ms',
                'offline_capable': True,
                'preference_axes': ['speed', 'low_cost', 'offline_privacy'],
            },
            'connections': [
                {'to': 'prob:answer-query', 'kind': 'solves'},
                {'to': 'bench:60q-live', 'kind': 'verified_by'},
                {'to': 'node:micro-phrasing', 'kind': 'escalates_to'},
                {'to': 'cond:punctuation-mismatch', 'kind': 'fails_when'},
            ],
        },
        {
            'id': 'node:micro-phrasing',
            'title': 'Micro-Model Plain-Language Phraser',
            'level': 76,
            'attributes': {
                'execution_layer': 'micro_model',
                'determinism': 'stochastic',
                'cost_band': 'sub_cent',
                'latency_band': 'sub_1s',
                'offline_capable': False,
                'preference_axes': ['plain_language', 'low_cost'],
            },
            'connections': [
                {'to': 'prob:answer-query', 'kind': 'solves'},
                {'to': 'node:frontier-reasoner', 'kind': 'escalates_to'},
            ],
        },
        {
            'id': 'node:frontier-reasoner',
            'title': 'Frontier Deep Reasoning Model',
            'level': 90,
            'attributes': {
                'execution_layer': 'frontier_model',
                'determinism': 'stochastic',
                'cost_band': 'heavy',
                'latency_band': 'multi_second',
                'offline_capable': False,
                'preference_axes': ['depth'],
            },
            'connections': [{'to': 'prob:answer-query', 'kind': 'solves'}],
        },
    ]

    # 1. Speed-first SMB picks deterministic tool first & excludes heavy frontier cost
    plan1 = pr.route_problem('prob:answer-query', graph, cell.default_profiles['speed_first_smb'], cell)
    assert plan1['selected_primary']['id'] == 'node:det-lookup'
    assert plan1['escalation_chain'] == ['node:det-lookup', 'node:micro-phrasing', 'node:frontier-reasoner']
    assert all(c['id'] != 'node:frontier-reasoner' for c in plan1['ranked_candidates'])

    # 2. When active failure boundary fires on deterministic tool, micro-model wins cleanly!
    plan2 = pr.route_problem(
        'prob:answer-query',
        graph,
        cell.default_profiles['speed_first_smb'],
        cell,
        active_conditions={'cond:punctuation-mismatch'},
    )
    assert plan2['selected_primary']['id'] == 'node:micro-phrasing'

    # 3. Offline-only tenant filters out cloud models completely
    plan3 = pr.route_problem('prob:answer-query', graph, cell.default_profiles['zero_dollar_offline'], cell)
    assert plan3['selected_primary']['id'] == 'node:det-lookup'
    assert len(plan3['ranked_candidates']) == 1


if __name__ == '__main__':
    test_zero_hardcoded_values_ast_gate()
    test_domain_agnostic_naming_gate()
    test_schema_proposal_valid_jsonl()
    test_multilayer_routing_and_tenant_preferences()
    print('ALL PREFERENCE ROUTER CONFORMANCE & MULTI-LAYER TESTS PASSED!')
