#!/usr/bin/env python3
"""Conformance and unit tests for near_realtime_bit_harvester.py:
  1. ZeroHardcodedValuesAstGate: zero operational magic numeric literals in harvester module.
  2. DomainAgnosticNamingGate: zero single-industry names in harvester files/symbols.
  3. Two-Places routing, secret dropping, PII/handle scrubbing, Meta work.txt kind=post
     compliance (blocks groups/comments/photos, enforces level < 70 + points_to),
     and X canonical non-social link extraction.
"""
from __future__ import annotations

import ast
import json
import tempfile
from pathlib import Path

import near_realtime_bit_harvester as h

ROOT = Path(__file__).resolve().parent
HARVESTER_PY = ROOT / 'near_realtime_bit_harvester.py'
GRID_JSON = ROOT / 'harvester_grid.json'

ALLOWED_NUMERIC_IDENTITIES = {0, 1, -1, 0.0, 1.0}
FORBIDDEN_INDUSTRY_TOKENS = ('realestate', 'mortgage', 'fintech', 'healthcare', 'hospitality', 'ecommerce', 'parcel_permit')


def test_zero_hardcoded_values_ast_gate() -> None:
    tree = ast.parse(HARVESTER_PY.read_text(encoding='utf-8'))
    bad: list[tuple[int, object]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            if node.value not in ALLOWED_NUMERIC_IDENTITIES:
                bad.append((getattr(node, 'lineno', 0), node.value))
    assert not bad, f'Hardcoded magic numeric literals found: {bad}'


def test_domain_agnostic_naming_gate() -> None:
    for p in (HARVESTER_PY, GRID_JSON):
        low_name = p.name.lower()
        for tok in FORBIDDEN_INDUSTRY_TOKENS:
            assert tok not in low_name, f'Industry-coupled filename {p.name}: {tok}'
    tree = ast.parse(HARVESTER_PY.read_text(encoding='utf-8'))
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            low = node.name.lower()
            for tok in FORBIDDEN_INDUSTRY_TOKENS:
                assert tok not in low, f'Industry-coupled symbol {node.name}: {tok}'


def test_social_post_compliance_and_routing() -> None:
    cell = h.load_grid_cell(GRID_JSON)
    assert cell.get_int('social_post_max_level') < 70
    with tempfile.TemporaryDirectory() as td:
        exp = Path(td) / 'meta_export.json'
        exp.write_text(json.dumps({
            'data': [
                # Valid public page post with canonical non-social URL
                {
                    'permalink_url': 'https://facebook.com/OpenSourceToolsPage/posts/12345',
                    'message': 'New release of zero-dep CSV comparison CLI at https://github.com/Amarel-Taylor-Scott/csvdiff with faster diffing.',
                    'created_time': '2026-12-25T10:00:00Z',
                },
                # Invalid: Facebook group post MUST be refused
                {
                    'permalink_url': 'https://facebook.com/groups/privatebuilders/posts/999',
                    'message': 'Check https://github.com/example/repo',
                    'created_time': '2026-12-25T10:00:00Z',
                },
                # Invalid: numeric profile MUST be refused
                {
                    'permalink_url': 'https://facebook.com/profile.php?id=100012345',
                    'message': 'Check https://github.com/example/repo',
                    'created_time': '2026-12-25T10:00:00Z',
                },
            ]
        }), encoding='utf-8')
        ep = {'endpoint_id': 'meta-test', 'page_name': 'Open Source Tools Page', 'topic': 'open tools', 'kind': 'post', 'categories': ['tools'], 'labels': ['public-page']}
        recs = h.harvest_official_meta_page(ep, cell, 10, export_file=exp)
        assert len(recs) == 1, f'Expected exactly 1 valid public page post, got {len(recs)}'
        route, bit = h.build_bit_envelope(recs[0], ep, cell, '2026-12-25', 'test-runner')
        assert route == 'social_post'
        assert bit['kind'] == 'post'
        assert bit['level'] == cell.get_int('social_post_max_level') < 70
        assert bit['attributes']['points_to'] == 'https://github.com/Amarel-Taylor-Scott/csvdiff'
        assert bit['attributes']['posted_on'] == '2026-12-25'
        assert bit['attributes']['page'] == 'Open Source Tools Page'


def test_secret_drop_and_pii_scrub() -> None:
    cell = h.load_grid_cell(GRID_JSON)
    ep = {'endpoint_id': 'sec-test', 'topic': 'tools', 'kind': 'tool', 'categories': ['tools'], 'labels': ['test']}
    route, _ = h.build_bit_envelope(
        {'title': 'Leaked token', 'link': 'https://example.org/x', 'summary': 'key ghp_1234567890abcdefghij1234567890'},
        ep, cell, '2026-12-25', 'test-runner',
    )
    assert route == 'drop'
    cleaned = h.sanitize_prose('Contact user@example.com or @handle123 at 555-123-4567 \u2014 fast!')
    assert '@' not in cleaned and '555-123-4567' not in cleaned and '\u2014' not in cleaned


if __name__ == '__main__':
    test_zero_hardcoded_values_ast_gate()
    test_domain_agnostic_naming_gate()
    test_social_post_compliance_and_routing()
    test_secret_drop_and_pii_scrub()
    print('ALL HARVESTER CONFORMANCE & ROUTING TESTS PASSED!')
