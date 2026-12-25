#!/usr/bin/env python3
"""Zero-dependency live multi-engine, multi-locale discovery probe for AI agents.

Executes real unauthenticated JSON API queries across four distinct public sources
(OpenAlex with language filter, Hacker News Algolia, Lobste.rs tag feeds, and
Devpost Open Hackathons) using bounds resolved from `search_grid.json`.
"""
from __future__ import annotations

import argparse
import json
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import query_planner as qp

ROOT = Path(__file__).resolve().parent
UA = 'AgentSearchEnginesDirectory/1.0 (+https://intel.teleionlabs.com/work.txt)'


def _get_json(url: str, timeout_s: int) -> Any:
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=timeout_s) as r:
        return json.loads(r.read().decode('utf-8', errors='replace'))


def run_live_probe(query: str, locales: list[str], grid_path: Path) -> dict[str, Any]:
    cell = qp.load_search_grid(grid_path)
    q_clean = query.strip()[: cell.get_int('max_query_chars')]
    per_source = cell.get_int('min_independent_web_engines')
    timeout_s = cell.get_int('max_engines_per_plan') + cell.get_int('max_engines_per_plan')
    active_locales = [loc for loc in locales if loc in cell.locale_profiles][: cell.get_int('max_locales_per_query')]
    if not active_locales:
        active_locales = ['en-US']

    results: list[dict[str, Any]] = []
    errors: list[str] = []

    # 1. OpenAlex multilingual open-access works per requested language
    seen_langs: set[str] = set()
    for loc in active_locales:
        iso = str(cell.locale_profiles[loc].get('language', 'en')).split('-')[0]
        if iso in seen_langs:
            continue
        seen_langs.add(iso)
        enc = urllib.parse.quote(q_clean, safe='')
        url = f'https://api.openalex.org/works?search={enc}&filter=language:{iso},is_oa:true&per-page={per_source}'
        try:
            d = _get_json(url, timeout_s)
            total = int((d.get('meta') or {}).get('count') or 0)
            for w in (d.get('results') or [])[:per_source]:
                results.append({
                    'source': f'openalex:{iso}',
                    'locale': loc,
                    'title': str(w.get('display_name') or ''),
                    'url': str(w.get('doi') or w.get('id') or ''),
                    'corpus_total_in_locale': total,
                })
        except Exception as exc:
            errors.append(f'openalex:{iso}: {exc}')

    # 2. Hacker News Algolia live indie/engineering search
    try:
        enc = urllib.parse.quote(q_clean, safe='')
        hn = _get_json(f'https://hn.algolia.com/api/v1/search?query={enc}&hitsPerPage={per_source}', timeout_s)
        for h in (hn.get('hits') or [])[:per_source]:
            u = str(h.get('url') or '')
            if u.startswith('https://'):
                results.append({'source': 'hn_algolia', 'locale': 'en-US', 'title': str(h.get('title') or ''), 'url': u})
    except Exception as exc:
        errors.append(f'hn_algolia: {exc}')

    # 3. Devpost active open hackathons search
    try:
        enc = urllib.parse.quote(q_clean, safe='')
        dp = _get_json(f'https://devpost.com/api/hackathons?search={enc}&status[]=open&per_page={per_source}', timeout_s)
        for hk in (dp.get('hackathons') or [])[:per_source]:
            u = str(hk.get('url') or '')
            if u.startswith('https://'):
                results.append({'source': 'devpost_open', 'locale': 'global', 'title': str(hk.get('title') or ''), 'url': u})
    except Exception as exc:
        errors.append(f'devpost_open: {exc}')

    return {'query': q_clean, 'locales': active_locales, 'result_count': len(results), 'results': results, 'errors': errors}


def main() -> int:
    parser = argparse.ArgumentParser(description='Live multi-engine, multi-locale discovery probe.')
    parser.add_argument('query')
    parser.add_argument('--locales', default='en-US,es-419,de-DE')
    parser.add_argument('--grid', type=Path, default=ROOT / 'search_grid.json')
    args = parser.parse_args()
    locs = [x.strip() for x in args.locales.split(',') if x.strip()]
    out = run_live_probe(args.query, locs, args.grid)
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
