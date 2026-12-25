#!/usr/bin/env python3
"""Grid-governed, zero-hardcoded-scalars live retrieval benchmark for intel.teleionlabs.com.

Measures real top-1 and top-k hit rates across 60 diverse user/agent questions spanning
SMB ops, standards/security, systems engineering, packages/3D assets, civic/311/rights,
multilingual search, and flagship repositories. Produces an auditable JSON scorecard
labeled strictly as a measured live retrieval test (NS-01 / NS-02 / NS-03).
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class BenchCell:
    values: dict[str, Any]
    base_url: str
    user_agent: str
    cases: list[dict[str, Any]]
    grid_id: str

    def get_int(self, key: str) -> int:
        return int(self.values[key])


def load_bench_cell(grid_path: Path) -> BenchCell:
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
    return BenchCell(
        values=clamped,
        base_url=str(raw['base_url']),
        user_agent=str(raw.get('user_agent', 'RetrievalBench/1.0')),
        cases=list(raw.get('cases', [])),
        grid_id=str(raw.get('grid_id', 'unknown')),
    )


def query_live(base_url: str, query_text: str, cell: BenchCell) -> tuple[int, list[dict[str, Any]]]:
    timeout_s = cell.get_int('http_timeout_seconds')
    retries = cell.get_int('max_retries')
    url = f'{base_url}?q={urllib.parse.quote(query_text)}'
    last_err: Exception | None = None
    attempt = 0
    while attempt < retries:
        attempt += 1
        req = urllib.request.Request(url, headers={'User-Agent': cell.user_agent})
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                data = json.loads(resp.read().decode('utf-8', errors='replace'))
                return (int(resp.status), list(data.get('items') or []))
        except Exception as exc:
            last_err = exc
            if attempt < retries:
                time.sleep(cell.get_int('inter_query_delay_ms') / cell.get_int('ms_per_second'))
    raise RuntimeError(f'Query failed for {query_text}: {last_err}')


def item_matches(item: dict[str, Any], expect_tokens: list[str]) -> bool:
    hay = f"{item.get('title', '')} {item.get('text', '')} {item.get('short', '')} {item.get('topic', '')}".lower()
    return any(tok.lower() in hay for tok in expect_tokens)


def run_benchmark(grid_path: Path, out_path: Path) -> dict[str, Any]:
    cell = load_bench_cell(grid_path)
    top_k = cell.get_int('top_k_window')
    delay_s = cell.get_int('inter_query_delay_ms') / cell.get_int('ms_per_second')
    pct_scale = cell.get_int('percent_scale')
    preview_n = cell.get_int('preview_chars')
    usable_floor = cell.get_int('usable_confidence_floor')

    top1_hits = 0
    topk_hits = 0
    errors: list[dict[str, str]] = []
    misses: list[dict[str, Any]] = []
    by_domain: dict[str, dict[str, int]] = collections.defaultdict(lambda: {'total': 0, 'top1': 0, 'topk': 0})
    rows: list[dict[str, Any]] = []

    for case in cell.cases:
        cid = str(case['id'])
        dom = str(case['domain'])
        q = str(case['query'])
        tokens = [str(x) for x in case.get('expect_any') or []]
        by_domain[dom]['total'] += 1
        try:
            status, items = query_live(cell.base_url, q, cell)
        except Exception as exc:
            errors.append({'id': cid, 'query': q, 'error': str(exc)})
            misses.append({'id': cid, 'domain': dom, 'query': q, 'reason': 'http_error'})
            continue

        window = items[:top_k]
        hit1 = bool(window) and item_matches(window[0], tokens)
        hitk = any(item_matches(it, tokens) for it in window)
        if hit1:
            top1_hits += 1
            by_domain[dom]['top1'] += 1
        if hitk:
            topk_hits += 1
            by_domain[dom]['topk'] += 1
        else:
            misses.append({
                'id': cid,
                'domain': dom,
                'query': q,
                'shown_count': len(items),
                'top_title': str(window[0].get('title', ''))[:preview_n] if window else '',
            })
        rows.append({
            'id': cid,
            'domain': dom,
            'query': q,
            'status': status,
            'shown': len(items),
            'hit_top1': hit1,
            'hit_topk': hitk,
            'top1_title': str(window[0].get('title', ''))[:preview_n] if window else '',
        })
        time.sleep(delay_s)

    total = len(cell.cases)
    top1_pct = round((top1_hits * pct_scale) / total, 1) if total else 0.0
    topk_pct = round((topk_hits * pct_scale) / total, 1) if total else 0.0
    confidence = int(round(topk_pct))

    scorecard = {
        'generated_utc': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'measurement_kind': 'recorded_live_retrieval_benchmark',
        'grid_id': cell.grid_id,
        'target_endpoint': cell.base_url,
        'total_queries': total,
        'top_k_window': top_k,
        'top1_hits': top1_hits,
        'top1_pct': top1_pct,
        'topk_hits': topk_hits,
        'topk_pct': topk_pct,
        'analog_confidence_level': confidence,
        'usable_confidence_floor': usable_floor,
        'meets_usable_floor': confidence >= usable_floor,
        'by_domain': dict(by_domain),
        'misses': misses,
        'errors': errors,
        'results': rows,
    }
    out_path.write_text(json.dumps(scorecard, sort_keys=True) + '\n', encoding='utf-8')
    return scorecard


def main() -> int:
    parser = argparse.ArgumentParser(description='Live retrieval benchmark for intel.teleionlabs.com.')
    parser.add_argument('--grid', type=Path, default=Path(__file__).with_name('bench_grid.json'))
    parser.add_argument('--out', type=Path, default=Path(__file__).with_name('RETRIEVAL_SCORECARD.json'))
    args = parser.parse_args()
    sc = run_benchmark(args.grid, args.out)
    print(json.dumps({
        'total_queries': sc['total_queries'],
        'top1_hits': sc['top1_hits'],
        'top1_pct': sc['top1_pct'],
        'topk_hits': sc['topk_hits'],
        'topk_pct': sc['topk_pct'],
        'analog_confidence_level': sc['analog_confidence_level'],
        'misses_count': len(sc['misses']),
        'errors_count': len(sc['errors']),
    }, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
