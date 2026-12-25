#!/usr/bin/env python3
"""Automated conformance and functional tests for Autonomous Bit-Factory v4."""
from __future__ import annotations

import ast
import json
import tempfile
from pathlib import Path

import autonomous_bit_factory as bf

ROOT = Path(__file__).resolve().parent
FACTORY_PY = ROOT / 'autonomous_bit_factory.py'
GRID_JSON = ROOT / 'factory_grid.json'

ALLOWED_NUMERIC_IDENTITIES = {0, 1, -1, 0.0, 1.0}
FORBIDDEN_INDUSTRY_TOKENS = ('realestate', 'mortgage', 'fintech', 'healthcare', 'hospitality', 'ecommerce')


def test_zero_hardcoded_values_ast_gate() -> None:
    tree = ast.parse(FACTORY_PY.read_text(encoding='utf-8'))
    bad = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            if node.value not in ALLOWED_NUMERIC_IDENTITIES:
                bad.append((getattr(node, 'lineno', 0), node.value))
    assert not bad, f'Hardcoded magic numbers in autonomous_bit_factory.py: {bad}'


def test_domain_agnostic_naming_gate() -> None:
    for p in (FACTORY_PY, GRID_JSON):
        for tok in FORBIDDEN_INDUSTRY_TOKENS:
            assert tok not in p.name.lower(), f'Industry token in filename {p.name}'
    tree = ast.parse(FACTORY_PY.read_text(encoding='utf-8'))
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            for tok in FORBIDDEN_INDUSTRY_TOKENS:
                assert tok not in node.name.lower(), f'Industry token in symbol {node.name}'


def test_public_boundary_sharding_and_peer_edges() -> None:
    cell = bf.load_factory_cell(GRID_JSON)
    assert cell.get_int('max_bits_per_shard') <= 2000
    with tempfile.TemporaryDirectory() as td:
        tdir = Path(td)
        src = tdir / 'sample.jsonl'
        rows = [
            {'id': 'pub:a', 'title': 'Same Title', 'text': 'Clean public record A.', 'link': 'https://example.org/a', 'topic': 'graph systems'},
            {'id': 'pub:b', 'title': 'Same Title', 'text': 'Clean public record B.', 'link': 'https://example.org/b', 'topic': 'graph systems'},
            {'id': 'pub:c', 'title': 'Record C', 'text': 'Clean public record C.', 'link': 'https://example.org/c', 'topic': 'graph systems'},
            # Must be rejected: private own: prefix
            {'id': 'own:secret', 'title': 'Private', 'text': 'Internal', 'link': 'https://example.org/p', 'topic': 'graph systems'},
            # Must be rejected: secret token
            {'id': 'pub:leak', 'title': 'Leak', 'text': 'ghp_1234567890abcdefghijklmnop', 'link': 'https://example.org/l', 'topic': 'graph systems'},
            # Must be rejected: local home path
            {'id': 'pub:home', 'title': 'Home', 'text': 'Lives in /home/username/secret', 'link': 'https://example.org/h', 'topic': 'graph systems'},
        ]
        src.write_text(''.join(json.dumps(r) + '\n' for r in rows), encoding='utf-8')
        out = tdir / 'out'
        receipt = bf.compile_public_shards([src], out, cell)
        assert receipt['records_compiled'] == 3, receipt
        assert receipt['synthesized_peer_edges'] >= 3, receipt
        assert receipt['refused_counts'].get('forbidden_private_id_prefix') == 1
        assert receipt['refused_counts'].get('secret_pattern_detected') == 1
        assert receipt['refused_counts'].get('forbidden_local_path_substring') == 1
        compiled = [json.loads(l) for l in (out / 'graph' / 'items.jsonl').read_text(encoding='utf-8').splitlines() if l.strip()]
        titles = [r['title'] for r in compiled]
        assert len(set(titles)) == 3, f'Titles not disambiguated: {titles}'


if __name__ == '__main__':
    test_zero_hardcoded_values_ast_gate()
    test_domain_agnostic_naming_gate()
    test_public_boundary_sharding_and_peer_edges()
    print('ALL AUTONOMOUS BIT-FACTORY CONFORMANCE TESTS PASSED!')
