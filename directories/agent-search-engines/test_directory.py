#!/usr/bin/env python3
"""Automated conformance and functional tests for agent-search-engines-directory."""
from __future__ import annotations

import ast
import json
from pathlib import Path

import query_planner as qp

ROOT = Path(__file__).resolve().parent
ALLOWED_NUMERIC_IDENTITIES = {0, 1, -1, 0.0, 1.0}
FORBIDDEN_INDUSTRY = ('realestate', 'mortgage', 'fintech', 'hospitality', 'ecommerce')


def test_zero_hardcoded_values_ast_gate() -> None:
    for fname in ('query_planner.py', 'live_multilingual_probe.py'):
        tree = ast.parse((ROOT / fname).read_text(encoding='utf-8'))
        bad = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                if node.value not in ALLOWED_NUMERIC_IDENTITIES:
                    bad.append((getattr(node, 'lineno', 0), node.value))
        assert not bad, f'Hardcoded magic numbers in {fname}: {bad}'


def test_live_probe_module_imports_cleanly() -> None:
    import live_multilingual_probe as lmp

    assert callable(getattr(lmp, 'run_live_probe', None))


def test_domain_agnostic_naming_gate() -> None:
    for p in ROOT.glob('*.py'):
        for tok in FORBIDDEN_INDUSTRY:
            assert tok not in p.name.lower(), f'Industry token in {p.name}'


def test_catalog_and_4_quadrant_multilingual_plan() -> None:
    catalog = qp.load_catalog(ROOT / 'catalog' / 'search_engines.json')
    cell = qp.load_search_grid(ROOT / 'search_grid.json')
    assert len(catalog) >= 120, f'Expected >=120 engines, got {len(catalog)}'
    seen = set()
    for e in catalog:
        assert e['id'] not in seen
        seen.add(e['id'])
        assert e['url'].startswith('https://'), f'Non-https url: {e["url"]}'
    plan = qp.build_diverse_search_plan('open source robotics safety', ['en-US', 'ja-JP', 'de-DE', 'es-419'], catalog, cell)
    quads = {s['quadrant'] for s in plan['steps']}
    assert quads == {'independent_web', 'regional_locale', 'primary_academic_gov', 'archive_code_community'}, f'Missing quadrants: {quads}'
    assert len(plan['steps']) == cell.get_int('max_engines_per_plan')
    graph_lines = [json.loads(l) for l in (ROOT / 'graph' / 'items.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
    assert len(graph_lines) >= len(catalog)


if __name__ == '__main__':
    test_zero_hardcoded_values_ast_gate()
    test_live_probe_module_imports_cleanly()
    test_domain_agnostic_naming_gate()
    test_catalog_and_4_quadrant_multilingual_plan()
    print('ALL AGENT SEARCH ENGINES DIRECTORY TESTS PASSED!')
