#!/usr/bin/env python3
"""AST and domain-agnostic conformance test for retrieval_bench."""
from __future__ import annotations

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BENCH_PY = ROOT / 'eval_intel_retrieval.py'
ALLOWED = {0, 1, -1, 0.0, 1.0}
FORBIDDEN = ('realestate', 'mortgage', 'fintech', 'hospitality', 'ecommerce')


def test_zero_hardcoded_values_ast_gate() -> None:
    tree = ast.parse(BENCH_PY.read_text(encoding='utf-8'))
    bad = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            if node.value not in ALLOWED:
                bad.append((getattr(node, 'lineno', 0), node.value))
    assert not bad, f'Hardcoded magic numbers in eval_intel_retrieval.py: {bad}'


def test_domain_agnostic_naming_gate() -> None:
    for p in ROOT.glob('*.py'):
        for tok in FORBIDDEN:
            assert tok not in p.name.lower(), f'Industry token in {p.name}'


if __name__ == '__main__':
    test_zero_hardcoded_values_ast_gate()
    test_domain_agnostic_naming_gate()
    print('ALL RETRIEVAL BENCHMARK CONFORMANCE TESTS PASSED!')
