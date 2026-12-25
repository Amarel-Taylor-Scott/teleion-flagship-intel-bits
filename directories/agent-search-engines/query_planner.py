#!/usr/bin/env python3
"""Grid-governed multi-engine, multi-locale query planner for diverse agent discovery.

Design invariants:
  - Zero hardcoded operational magic scalars: every engine quota, quadrant floor,
    locale cap, and query bound is resolved from `search_grid.json` with clamping.
  - Domain-agnostic universal computational primitives (`engine`, `quadrant`, `locale`,
    `plan`, `grid_cell`, `operator`).
"""
from __future__ import annotations

import json
import urllib.parse
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class SearchGridCell:
    values: dict[str, Any]
    locale_profiles: dict[str, dict[str, Any]]
    grid_id: str

    def get_int(self, key: str) -> int:
        return int(self.values[key])

    def get_bool(self, key: str) -> bool:
        return bool(self.values[key])

    def get_str(self, key: str) -> str:
        return str(self.values[key])


def load_search_grid(grid_path: Path) -> SearchGridCell:
    raw = json.loads(grid_path.read_text(encoding='utf-8'))
    axes = raw['axes']
    active = raw['active_cell']
    clamped: dict[str, Any] = {}
    for name, spec in axes.items():
        val = active.get(name, spec['default'])
        kind = spec['kind']
        if kind == 'integer_range':
            clamped[name] = max(int(spec['low']), min(int(spec['high']), int(val)))
        elif kind == 'choice':
            choices = list(spec['choices'])
            clamped[name] = val if val in choices else spec['default']
        elif kind == 'boolean':
            clamped[name] = bool(val)
        else:
            clamped[name] = val
    return SearchGridCell(
        values=clamped,
        locale_profiles=dict(raw.get('locale_profiles', {})),
        grid_id=str(raw.get('grid_id', 'search-grid')),
    )


def load_catalog(catalog_path: Path) -> list[dict[str, Any]]:
    raw = json.loads(catalog_path.read_text(encoding='utf-8'))
    return list(raw.get('engines', []))


def score_engine(engine: dict[str, Any], locales: list[str], prefer_open_api: bool) -> int:
    score = 0
    eng_locales = set(engine.get('locales') or [])
    for loc in locales:
        lang = loc.split('-')[0]
        if loc in eng_locales or lang in eng_locales or 'global' in eng_locales:
            score += 1
    if prefer_open_api and engine.get('has_api'):
        score += 1
    if engine.get('independent_index'):
        score += 1
    return score


def format_query_url(engine: dict[str, Any], query: str, locale_profile: dict[str, Any]) -> str:
    template = str(engine.get('query_url_template') or '')
    if not template:
        return str(engine.get('url') or '')
    encoded = urllib.parse.quote_plus(query)
    lang = str(locale_profile.get('language', 'en'))
    region = str(locale_profile.get('region', 'US'))
    url = template.replace('{q}', encoded).replace('{lang}', lang).replace('{region}', region)
    return url


def build_diverse_search_plan(
    query: str,
    locales: list[str],
    catalog: list[dict[str, Any]],
    cell: SearchGridCell,
) -> dict[str, Any]:
    """Build a 4-quadrant anti-echo-chamber search plan across engines and locales."""
    q_clean = query.strip()[: cell.get_int('max_query_chars')]
    max_loc = cell.get_int('max_locales_per_query')
    active_locales = [loc for loc in locales if loc in cell.locale_profiles][:max_loc]
    if not active_locales:
        active_locales = ['en-US']

    prefer_api = cell.get_bool('prefer_open_api')
    max_total = cell.get_int('max_engines_per_plan')

    quadrant_quotas = [
        ('independent_web', cell.get_int('min_independent_web_engines')),
        ('regional_locale', cell.get_int('min_regional_engines')),
        ('primary_academic_gov', cell.get_int('min_primary_academic_or_gov_engines')),
        ('archive_code_community', cell.get_int('min_archive_or_community_engines')),
    ]

    selected: list[dict[str, Any]] = []
    seen_ids: set[str] = set()

    for quadrant, quota in quadrant_quotas:
        pool = [e for e in catalog if e.get('quadrant') == quadrant and e.get('id') not in seen_ids]
        pool.sort(key=lambda e: (-score_engine(e, active_locales, prefer_api), str(e.get('id'))))
        picked = 0
        for eng in pool:
            if picked >= quota or len(selected) >= max_total:
                break
            seen_ids.add(str(eng['id']))
            # Pick best matching locale for this engine
            chosen_loc = active_locales[0]
            eng_locs = set(eng.get('locales') or [])
            for loc in active_locales:
                if loc in eng_locs or loc.split('-')[0] in eng_locs:
                    chosen_loc = loc
                    break
            prof = cell.locale_profiles[chosen_loc]
            cctlds = list(prof.get('cctlds') or [])
            site_filter = f'site:{cctlds[0]}' if cctlds else ''
            selected.append({
                'engine_id': eng['id'],
                'name': eng['name'],
                'quadrant': quadrant,
                'locale': chosen_loc,
                'accept_language': prof.get('accept_language', 'en-US'),
                'suggested_cctld_operator': site_filter,
                'has_api': bool(eng.get('has_api')),
                'independent_index': bool(eng.get('independent_index')),
                'query_url': format_query_url(eng, q_clean, prof),
                'home_url': eng['url'],
            })
            picked += 1

    return {
        'grid_id': cell.grid_id,
        'diversity_mode': cell.get_str('diversity_mode'),
        'query': q_clean,
        'locales': active_locales,
        'engine_count': len(selected),
        'steps': selected,
    }
