#!/usr/bin/env python3
"""Zero-dependency CLI for agent-search-engines-directory."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import query_planner as qp

ROOT = Path(__file__).resolve().parent
CATALOG_PATH = ROOT / 'catalog' / 'search_engines.json'
GRID_PATH = ROOT / 'search_grid.json'


def main() -> int:
    parser = argparse.ArgumentParser(description='Diverse global & multilingual search engine directory and query planner.')
    sub = parser.add_subparsers(dest='cmd', required=True)

    p_list = sub.add_parser('list', help='List search engines with optional filters')
    p_list.add_argument('--quadrant', default='')
    p_list.add_argument('--locale', default='')
    p_list.add_argument('--api-only', action='store_true')

    p_search = sub.add_parser('search', help='Keyword search across engine names and descriptions')
    p_search.add_argument('term')

    p_plan = sub.add_parser('plan', help='Generate a 4-quadrant multi-locale search plan')
    p_plan.add_argument('query')
    p_plan.add_argument('--locales', default='en-US,ja-JP,de-DE,es-419', help='Comma-separated locale codes')

    sub.add_parser('locales', help='List all configured locale profiles with ccTLDs and headers')
    sub.add_parser('stats', help='Show catalog counts by quadrant and API availability')

    args = parser.parse_args()
    catalog = qp.load_catalog(CATALOG_PATH)
    cell = qp.load_search_grid(GRID_PATH)

    if args.cmd == 'list':
        rows = catalog
        if args.quadrant:
            rows = [e for e in rows if e.get('quadrant') == args.quadrant]
        if args.locale:
            lang = args.locale.split('-')[0]
            rows = [e for e in rows if args.locale in e.get('locales', []) or lang in e.get('locales', [])]
        if args.api_only:
            rows = [e for e in rows if e.get('has_api')]
        for e in rows:
            print(f"{e['id']:24s} | {e['quadrant']:22s} | api={str(e['has_api']):5s} | {e['name']} -> {e['url']}")
        print(f'Total: {len(rows)}')
    elif args.cmd == 'search':
        t = args.term.lower()
        hits = [e for e in catalog if t in (e['name'] + ' ' + e['description'] + ' ' + e['category']).lower()]
        for e in hits:
            print(f"{e['id']:24s} | {e['name']} ({e['quadrant']}) -> {e['url']}")
        print(f'Matches: {len(hits)}')
    elif args.cmd == 'plan':
        locs = [x.strip() for x in args.locales.split(',') if x.strip()]
        plan = qp.build_diverse_search_plan(args.query, locs, catalog, cell)
        print(json.dumps(plan, indent=2, ensure_ascii=False))
    elif args.cmd == 'locales':
        for loc, prof in sorted(cell.locale_profiles.items()):
            print(f"{loc:8s} | lang={prof['language']:7s} | ccTLDs={','.join(prof['cctlds']):28s} | Accept-Language={prof['accept_language']}")
    elif args.cmd == 'stats':
        quads: dict[str, int] = {}
        apis = 0
        indep = 0
        for e in catalog:
            quads[e['quadrant']] = quads.get(e['quadrant'], 0) + 1
            apis += int(bool(e.get('has_api')))
            indep += int(bool(e.get('independent_index')))
        print(json.dumps({'total_engines': len(catalog), 'with_api': apis, 'independent_index': indep, 'locales_configured': len(cell.locale_profiles), 'by_quadrant': quads}, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
