#!/usr/bin/env python3
"""Universal, grid-governed near-real-time source harvester and Two-Places bit router.

Design invariants:
  - Zero hardcoded operational magic scalars: every timeout, limit, length bound,
    confidence floor/ceiling, retry count, and policy host list is loaded from a
    declarative NodeGrid JSON specification (`harvester_grid.json`) with runtime
    ParameterBounds clamping.
  - Strictly compliant source access: uses public Atom/RSS feeds, public JSON APIs,
    official X API v2 (when X_BEARER_TOKEN is provided), official Meta Graph API
    public Page feeds or owner-supplied JSON exports (when META_PAGE_ACCESS_TOKEN
    or --social-export is provided), and local directory crawlers. NEVER automates
    login walls, NEVER bypasses CAPTCHAs/anti-bot gates, NEVER reads private groups
    or reader comments, and NEVER emits private person details.
  - Automatic Two-Places routing:
      * public_live.jsonl   : canonical non-social https links passing gate checks
      * social_posts.jsonl  : work.txt-compliant kind=post/page records (points_to,
                              posted_on, page, level <= social_post_max_level)
      * private_own.jsonl   : internal / local / non-public findings (PII-scrubbed)
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Any

EMAIL_RE = re.compile(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}')
PHONE_RE = re.compile(r'(?<!\d)(?:\+\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?!\d)|\+\d{9,14}\b')
HANDLE_RE = re.compile(r'(?<![\w/@.`-])@[A-Za-z_]\w{2,}(?!/)\b')
SECRET_RE = re.compile(
    r'-----BEGIN|\b(?:sk|pk|rk)[-_](?:live|test|ant|proj)[-_]\w+|\bgh[pousr]_\w+|github_pat_|\bAKIA[0-9A-Z]+|\bxox[abprs]-|\bhf_[A-Za-z]+',
    re.I,
)
URL_RE = re.compile(r'https://[^\s"\'<>)\]]+')
HTML_TAG_RE = re.compile(r'<[^>]+>')
DASH_RE = re.compile(r'\s*[\u2014\u2013]\s*')
SPACE_RE = re.compile(r'\s+')
SLUG_RE = re.compile(r'[^a-z0-9-]+')


@dataclass(frozen=True)
class GridCell:
    """Clamped operational configuration resolved from a NodeGrid JSON file."""

    values: dict[str, Any]
    policy: dict[str, Any]
    endpoints: list[dict[str, Any]]
    grid_id: str

    def get_int(self, key: str) -> int:
        return int(self.values[key])

    def get_bool(self, key: str) -> bool:
        return bool(self.values[key])

    def get_str(self, key: str) -> str:
        return str(self.values[key])


def load_grid_cell(grid_path: Path) -> GridCell:
    raw = json.loads(grid_path.read_text(encoding='utf-8'))
    axes = raw['axes']
    active = raw['active_cell']
    clamped: dict[str, Any] = {}
    for axis_name, spec in axes.items():
        val = active.get(axis_name, spec['default'])
        kind = spec['kind']
        if kind == 'integer_range':
            low = int(spec['low'])
            high = int(spec['high'])
            iv = int(val)
            clamped[axis_name] = max(low, min(high, iv))
        elif kind == 'choice':
            choices = list(spec['choices'])
            clamped[axis_name] = val if val in choices else spec['default']
        elif kind == 'boolean':
            clamped[axis_name] = bool(val)
        else:
            clamped[axis_name] = val
    return GridCell(
        values=clamped,
        policy=dict(raw.get('policy', {})),
        endpoints=list(raw.get('endpoints', [])),
        grid_id=str(raw.get('grid_id', 'unknown-grid')),
    )


def sanitize_prose(raw: str) -> str:
    text = HTML_TAG_RE.sub(' ', str(raw or ''))
    text = DASH_RE.sub(', ', text)
    text = text.replace('\u2018', "'").replace('\u2019', "'").replace('\u201c', '"').replace('\u201d', '"')
    text = EMAIL_RE.sub('[redacted-contact]', text)
    text = PHONE_RE.sub('[redacted-number]', text)
    text = HANDLE_RE.sub('', text)
    text = SPACE_RE.sub(' ', text).strip()
    return text


def make_slug(raw: str) -> str:
    return SLUG_RE.sub('-', str(raw or '').lower()).strip('-') or 'record'


def has_secret(text: str) -> bool:
    return bool(SECRET_RE.search(text))


def is_ascii_compliant(text: str, cell: GridCell) -> bool:
    if not text:
        return False
    codepoint_lim = cell.get_int('ascii_codepoint_limit')
    pct_basis = cell.get_int('percent_basis')
    min_ratio_pct = cell.get_int('min_ascii_ratio_pct')
    ascii_count = sum(1 for ch in text if ord(ch) < codepoint_lim)
    return (ascii_count * pct_basis) >= (min_ratio_pct * len(text))


def host_matches(url: str, host_list: list[str]) -> bool:
    try:
        host = (urllib.parse.urlsplit(url).hostname or '').lower()
    except ValueError:
        return True
    return any(host == h or host.endswith('.' + h) for h in host_list)


def fetch_bytes(url: str, cell: GridCell, headers: dict[str, str] | None = None) -> bytes:
    timeout = cell.get_int('http_timeout_seconds')
    retries = cell.get_int('max_retries')
    backoff = cell.get_int('retry_backoff_seconds')
    req_headers = {'User-Agent': str(cell.policy.get('user_agent', 'SourceHarvester/1.0'))}
    if headers:
        req_headers.update(headers)
    last_err: Exception | None = None
    attempt = 0
    while attempt < retries:
        attempt += 1
        req = urllib.request.Request(url, headers=req_headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_err = exc
            if attempt < retries:
                time.sleep(backoff * attempt)
    raise RuntimeError(f'Fetch failed for {url}: {last_err}')


def parse_atom_or_rss(payload: bytes, limit: int) -> list[dict[str, str]]:
    root = ET.fromstring(payload)
    records: list[dict[str, str]] = []

    def strip_ns(tag: str) -> str:
        return tag.split('}')[-1] if '}' in tag else tag

    root_tag = strip_ns(root.tag).lower()
    if root_tag == 'feed':
        for entry in root:
            if strip_ns(entry.tag).lower() != 'entry':
                continue
            title = ''
            link = ''
            summary = ''
            published = ''
            for child in entry:
                cname = strip_ns(child.tag).lower()
                if cname == 'title' and child.text:
                    title = child.text
                elif cname == 'link':
                    href = child.attrib.get('href') or (child.text or '')
                    rel = child.attrib.get('rel', 'alternate')
                    if href and (not link or rel == 'alternate'):
                        link = href
                elif cname in ('summary', 'content') and child.text and not summary:
                    summary = child.text
                elif cname in ('updated', 'published') and child.text and not published:
                    published = child.text
            if title and link:
                records.append({'title': title, 'link': link, 'summary': summary, 'date': published})
            if len(records) >= limit:
                break
    else:
        for item in root.iter():
            if strip_ns(item.tag).lower() != 'item':
                continue
            title = ''
            link = ''
            summary = ''
            published = ''
            for child in item:
                cname = strip_ns(child.tag).lower()
                if cname == 'title' and child.text:
                    title = child.text
                elif cname == 'link' and child.text:
                    link = child.text
                elif cname in ('description', 'summary') and child.text and not summary:
                    summary = child.text
                elif cname in ('pubdate', 'date') and child.text and not published:
                    published = child.text
            if title and link:
                records.append({'title': title, 'link': link, 'summary': summary, 'date': published})
            if len(records) >= limit:
                break
    return records


def get_nested(row: dict[str, Any], path: str) -> Any:
    node: Any = row
    for part in path.split('.'):
        if isinstance(node, dict):
            node = node.get(part)
        else:
            return None
    return node


def parse_json_api(payload: bytes, endpoint: dict[str, Any], limit: int) -> list[dict[str, str]]:
    data = json.loads(payload.decode('utf-8', errors='replace'))
    items_path = str(endpoint.get('items_path', ''))
    node: Any = get_nested(data, items_path) if (items_path and isinstance(data, dict)) else data
    if not isinstance(node, list):
        return []
    t_field = str(endpoint.get('title_field', 'title'))
    t_prefix = str(endpoint.get('title_prefix', ''))
    l_field = str(endpoint.get('link_field', 'url'))
    s_field = str(endpoint.get('summary_field', 'text'))
    d_field = str(endpoint.get('date_field', 'created_at'))
    extras = list(endpoint.get('extra_fields') or [])
    prefix = str(endpoint.get('summary_prefix', 'Public API record'))
    out: list[dict[str, str]] = []
    for row in node:
        if not isinstance(row, dict):
            continue
        raw_title = str(get_nested(row, t_field) or '').strip()
        title = (t_prefix + raw_title) if (raw_title and t_prefix and not raw_title.lower().startswith(t_prefix.lower().strip())) else raw_title
        link = str(get_nested(row, l_field) or '').strip()
        base_summary = str(get_nested(row, s_field) or '').strip()
        extra_bits = []
        for ef in extras:
            ev = get_nested(row, str(ef))
            if ev is not None and str(ev).strip():
                extra_bits.append(f'{str(ef).split(".")[-1]}: {sanitize_prose(str(ev))}')
        summary = f'{prefix}: {base_summary}' if base_summary else f'{prefix}: {raw_title}.'
        if extra_bits:
            summary = f'{summary} ({"; ".join(extra_bits)}).'
        date_val = str(get_nested(row, d_field) or '').strip()
        if title and link.startswith('https://'):
            out.append({'title': title, 'link': link, 'summary': summary, 'date': date_val})
        if len(out) >= limit:
            break
    return out


def harvest_pypi_registry(endpoint: dict[str, Any], cell: GridCell, limit: int) -> list[dict[str, str]]:
    pkgs = list(endpoint.get('packages') or [])[:limit]
    out: list[dict[str, str]] = []
    for pkg in pkgs:
        url = f'https://pypi.org/pypi/{urllib.parse.quote(str(pkg))}/json'
        data = json.loads(fetch_bytes(url, cell).decode('utf-8', errors='replace'))
        info = data.get('info') or {}
        name = str(info.get('name') or pkg)
        ver = str(info.get('version') or '')
        summ = sanitize_prose(str(info.get('summary') or ''))
        lic = sanitize_prose(str(info.get('license') or 'open-source'))
        req_py = sanitize_prose(str(info.get('requires_python') or ''))
        proj_url = f'https://pypi.org/project/{name}/'
        urls = data.get('urls') or []
        upload_time = str(urls[0].get('upload_time_iso_8601') or '') if urls and isinstance(urls[0], dict) else ''
        out.append({
            'title': f'PyPI Package {name} v{ver}',
            'link': proj_url,
            'summary': f'Latest PyPI release {name} {ver} (requires Python {req_py or "3+"}, license: {lic}). {summ}',
            'date': upload_time,
        })
    return out


def harvest_npm_registry(endpoint: dict[str, Any], cell: GridCell, limit: int) -> list[dict[str, str]]:
    pkgs = list(endpoint.get('packages') or [])[:limit]
    out: list[dict[str, str]] = []
    for pkg in pkgs:
        enc = urllib.parse.quote(str(pkg), safe='@/')
        url = f'https://registry.npmjs.org/{enc}/latest'
        data = json.loads(fetch_bytes(url, cell).decode('utf-8', errors='replace'))
        name = str(data.get('name') or pkg)
        ver = str(data.get('version') or '')
        desc = sanitize_prose(str(data.get('description') or ''))
        lic = sanitize_prose(str(data.get('license') or 'open-source'))
        proj_url = f'https://www.npmjs.com/package/{name}'
        out.append({
            'title': f'npm Package {name} v{ver}',
            'link': proj_url,
            'summary': f'Latest npm registry release {name} {ver} (license: {lic}). {desc}',
            'date': '',
        })
    return out


def extract_canonical_non_social_url(text: str, blocked_hosts: list[str]) -> str:
    for match in URL_RE.findall(text or ''):
        cleaned = match.rstrip('.,;:)')
        if cleaned.startswith('https://') and not host_matches(cleaned, blocked_hosts):
            return cleaned
    return ''


def harvest_official_x_api(endpoint: dict[str, Any], cell: GridCell, limit: int) -> list[dict[str, str]]:
    """Sanctioned X API v2 recent-search adapter (requires X_BEARER_TOKEN env var).
    Resolves canonical non-social public HTTPS links only; never bypasses logins or anti-bot gates.
    """
    env_var = str(endpoint.get('env_token_var', 'X_BEARER_TOKEN'))
    token = os.environ.get(env_var, '').strip()
    if not token:
        return []
    query = urllib.parse.quote(str(endpoint.get('query', '')), safe='')
    url = (
        f'https://api.x.com/2/tweets/search/recent?query={query}'
        f'&max_results={limit}&tweet.fields=created_at,entities'
    )
    payload = fetch_bytes(url, cell, headers={'Authorization': f'Bearer {token}'})
    data = json.loads(payload.decode('utf-8', errors='replace'))
    blocked = list(cell.policy.get('blocked_public_hosts', []))
    out: list[dict[str, str]] = []
    for tw in data.get('data') or []:
        text = str(tw.get('text') or '')
        urls = [u.get('expanded_url', '') for u in (tw.get('entities', {}).get('urls') or [])]
        canonical = ''
        for u in urls:
            if u.startswith('https://') and not host_matches(u, blocked):
                canonical = u
                break
        if not canonical:
            canonical = extract_canonical_non_social_url(text, blocked)
        if not canonical:
            continue
        clean_summary = sanitize_prose(URL_RE.sub('', text))
        out.append({
            'title': clean_summary[: cell.get_int('max_title_chars')],
            'link': canonical,
            'summary': f'Referenced via official X API v2 feed pointing to canonical resource {canonical}. {clean_summary}',
            'date': str(tw.get('created_at') or ''),
        })
        if len(out) >= limit:
            break
    return out


def harvest_official_meta_page(
    endpoint: dict[str, Any],
    cell: GridCell,
    limit: int,
    export_file: Path | None = None,
) -> list[dict[str, Any]]:
    """Sanctioned Meta Graph API public Page adapter OR owner-supplied JSON export.
    Strictly enforces work.txt kind=post rules: public pages only (no groups, comments,
    photos, share links, or profile-by-number), requires canonical points_to https URL,
    short summary + at most one brief quoted sentence, level <= social_post_max_level.
    """
    rows: list[dict[str, Any]] = []
    if export_file and export_file.exists():
        loaded = json.loads(export_file.read_text(encoding='utf-8'))
        rows = loaded if isinstance(loaded, list) else list(loaded.get('data', []))
    else:
        env_var = str(endpoint.get('env_token_var', 'META_PAGE_ACCESS_TOKEN'))
        token = os.environ.get(env_var, '').strip()
        page_id = str(endpoint.get('page_id', '')).strip()
        if not token or not page_id:
            return []
        url = (
            f'https://graph.facebook.com/v21.0/{urllib.parse.quote(page_id)}/posts'
            f'?fields=message,permalink_url,created_time&limit={limit}'
        )
        payload = fetch_bytes(url, cell, headers={'Authorization': f'Bearer {token}'})
        rows = list(json.loads(payload.decode('utf-8', errors='replace')).get('data', []))

    blocked = list(cell.policy.get('blocked_public_hosts', []))
    forbidden_paths = list(cell.policy.get('forbidden_social_path_fragments', []))
    page_name = sanitize_prose(str(endpoint.get('page_name') or 'Public Page'))
    out: list[dict[str, Any]] = []
    date_len = cell.get_int('iso_date_length')
    for row in rows:
        permalink = str(row.get('permalink_url') or '').strip()
        msg = str(row.get('message') or '')
        created = str(row.get('created_time') or '')[:date_len]
        if not permalink.startswith('https://'):
            continue
        if any(frag in permalink.lower() for frag in forbidden_paths):
            continue
        points_to = str(row.get('points_to') or '').strip() or extract_canonical_non_social_url(msg, blocked)
        if not points_to.startswith('https://') or host_matches(points_to, blocked):
            continue
        quote_lim = cell.get_int('max_quote_chars')
        summary = sanitize_prose(URL_RE.sub('', msg))[:quote_lim]
        if not summary:
            continue
        out.append({
            'title': f'{page_name} post: {summary}',
            'link': permalink,
            'summary': f'Summary of public page post referencing {points_to}: {summary}',
            'date': created,
            'points_to': points_to,
            'page_name': page_name,
            'is_social_post': True,
        })
        if len(out) >= limit:
            break
    return out


def normalize_iso_date(raw: str, fallback_today: str) -> str:
    m = re.search(r'\b(\d{4}-\d{2}-\d{2})\b', str(raw or ''))
    return m.group(1) if m else fallback_today


def build_bit_envelope(
    record: dict[str, Any],
    endpoint: dict[str, Any],
    cell: GridCell,
    today: str,
    sender_tag: str,
) -> tuple[str, dict[str, Any]]:
    """Construct a Format-2 bit and route it to ('public', 'social_post', 'private', 'drop')."""
    max_t = cell.get_int('max_title_chars')
    max_body = cell.get_int('max_text_chars')
    max_short = cell.get_int('max_short_chars')
    min_body = cell.get_int('min_text_chars')
    max_labels = cell.get_int('max_labels')
    max_asked = cell.get_int('max_asked_as')
    digest_len = cell.get_int('id_digest_length')
    alias_lim = cell.get_int('alias_max_chars')
    subj_lim = cell.get_int('query_subject_chars')

    title = sanitize_prose(str(record.get('title', '')))[:max_t]
    link = str(record.get('link', '')).strip()
    summary = sanitize_prose(str(record.get('summary', '')))
    date_iso = normalize_iso_date(str(record.get('date', '')), today)
    topic = sanitize_prose(str(endpoint.get('topic', 'realtime updates')))
    kind = str(endpoint.get('kind', 'note'))
    eid = str(endpoint.get('endpoint_id', 'feed'))

    if not title or not link:
        return ('drop', {'reason': 'missing_title_or_link'})

    text = f'{summary} Observed via near-real-time feed {eid} on {date_iso}.'
    text = sanitize_prose(text)[:max_body]
    if len(text) < min_body:
        text = sanitize_prose(f'{title}. {text} Public reference available at source link.')[:max_body]

    if has_secret(title + ' ' + text + ' ' + link):
        return ('drop', {'reason': 'secret_pattern_detected'})
    if not is_ascii_compliant(text, cell):
        return ('drop', {'reason': 'non_ascii_text'})

    digest = hashlib.sha256(f'{eid}:{link}'.encode('utf-8')).hexdigest()[:digest_len]
    is_social = bool(record.get('is_social_post'))
    blocked_hosts = list(cell.policy.get('blocked_public_hosts', []))
    social_post_hosts = list(cell.policy.get('social_page_hosts_for_post_kind', []))

    attrs: dict[str, Any] = {
        'source_endpoint': eid,
        'grid_id': cell.grid_id,
        'harvested_at': today,
        'lives': 'link',
    }
    level = cell.get_int('default_public_level')
    route = 'public'

    if is_social and host_matches(link, social_post_hosts):
        kind = 'post'
        level = cell.get_int('social_post_max_level')
        attrs['points_to'] = str(record.get('points_to', ''))
        attrs['posted_on'] = date_iso
        attrs['page'] = str(record.get('page_name', 'Public Page'))
        route = 'social_post'
    elif (not link.startswith('https://')) or host_matches(link, blocked_hosts):
        route = 'private'
        attrs['raw_file'] = link
        attrs['raw_file_lives'] = 'private'

    mode = cell.get_str('route_mode')
    if mode == 'private_only':
        route = 'private'
    elif mode == 'public_verified_only' and route != 'public':
        return ('drop', {'reason': 'route_mode_public_only'})

    short_line = sanitize_prose(f'Near-real-time {kind} update ({date_iso}) tracked under {topic}.')[:max_short]
    labels = [make_slug(x) for x in list(endpoint.get('labels', []))[:max_labels]]
    asked_as = [
        sanitize_prose(f'latest {topic} update for {title.lower()[:subj_lim]}'),
        sanitize_prose(f'recent {kind} details on {topic}'),
    ][:max_asked]

    bit: dict[str, Any] = {
        'id': f'nrt:{make_slug(eid)}:{digest}',
        'title': title,
        'text': text,
        'link': link,
        'kind': kind,
        'topic': topic,
        'level': level,
        'at': date_iso,
        'by': sender_tag,
        'short': short_line,
        'categories': list(endpoint.get('categories', ['tools'])),
        'labels': labels,
        'other_names': [title[:alias_lim]],
        'asked_as': asked_as,
        'attributes': attrs,
    }
    return (route, bit)


def run_harvest(
    grid_path: Path,
    out_dir: Path,
    sender_tag: str,
    gate_module_dir: Path | None = None,
    social_export: Path | None = None,
    only_endpoints: set[str] | None = None,
) -> dict[str, Any]:
    cell = load_grid_cell(grid_path)
    out_dir.mkdir(parents=True, exist_ok=True)
    today = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%d')

    intel_gate = None
    if gate_module_dir and (gate_module_dir / 'intel_gate.py').exists():
        sys.path.insert(0, str(gate_module_dir))
        import intel_gate as ig  # type: ignore

        intel_gate = ig

    public_bits: list[dict[str, Any]] = []
    social_bits: list[dict[str, Any]] = []
    private_bits: list[dict[str, Any]] = []
    dropped: list[dict[str, Any]] = []
    errors: list[str] = []
    seen_ids: set[str] = set()
    seen_titles: set[str] = set()
    max_t_lim = cell.get_int('max_title_chars')
    digest_lim = cell.get_int('id_digest_length')

    global_cap = cell.get_int('max_items_per_endpoint')
    for ep in cell.endpoints:
        eid = str(ep.get('endpoint_id', 'unknown'))
        if only_endpoints and eid not in only_endpoints:
            continue
        if ep.get('enabled') is False and not (social_export and ep.get('adapter') == 'official_meta_page_feed'):
            continue
        adapter = str(ep.get('adapter', ''))
        ep_limit = min(global_cap, int(ep.get('max_items', global_cap)))
        try:
            if adapter == 'atom_feed':
                raw_bytes = fetch_bytes(str(ep['url']), cell)
                recs = parse_atom_or_rss(raw_bytes, ep_limit)
            elif adapter == 'json_api_feed':
                raw_bytes = fetch_bytes(str(ep['url']), cell)
                recs = parse_json_api(raw_bytes, ep, ep_limit)
            elif adapter == 'pypi_registry':
                recs = harvest_pypi_registry(ep, cell, ep_limit)
            elif adapter == 'npm_registry':
                recs = harvest_npm_registry(ep, cell, ep_limit)
            elif adapter == 'official_x_api_v2':
                recs = harvest_official_x_api(ep, cell, ep_limit)
            elif adapter == 'official_meta_page_feed':
                recs = harvest_official_meta_page(ep, cell, ep_limit, export_file=social_export)
            else:
                continue
        except Exception as exc:
            errors.append(f'{eid}: {exc}')
            continue

        for rec in recs:
            route, payload = build_bit_envelope(rec, ep, cell, today, sender_tag)
            if route == 'drop':
                dropped.append({'endpoint': eid, **payload})
                continue
            bid = payload['id']
            if bid in seen_ids:
                continue
            seen_ids.add(bid)
            t_key = payload['title'].lower()
            if t_key in seen_titles:
                tag_suffix = payload['at'] + ' ' + bid.split(':')[-1][:digest_lim]
                head_lim = max(0, max_t_lim - len(tag_suffix) - len(' ()'))
                payload['title'] = f"{payload['title'][:head_lim]} ({tag_suffix})"[:max_t_lim]
            seen_titles.add(payload['title'].lower())
            if route == 'public':
                if intel_gate is not None:
                    checked, reason = intel_gate.check(payload)
                    if not checked:
                        dropped.append({'endpoint': eid, 'id': bid, 'reason': reason})
                        continue
                public_bits.append(payload)
            elif route == 'social_post':
                social_bits.append(payload)
            else:
                private_bits.append(payload)

    def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
        with path.open('w', encoding='utf-8') as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + '\n')

    write_jsonl(out_dir / 'public_live.jsonl', public_bits)
    write_jsonl(out_dir / 'social_posts.jsonl', social_bits)
    write_jsonl(out_dir / 'private_own.jsonl', private_bits)

    receipt = {
        'generated_utc': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'grid_id': cell.grid_id,
        'public_count': len(public_bits),
        'social_post_count': len(social_bits),
        'private_count': len(private_bits),
        'dropped_count': len(dropped),
        'errors': errors,
    }
    (out_dir / 'harvest_receipt.json').write_text(json.dumps(receipt, sort_keys=True) + '\n', encoding='utf-8')
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser(description='Grid-governed near-real-time source harvester for Intel bits.')
    parser.add_argument('--grid', type=Path, default=Path(__file__).with_name('harvester_grid.json'))
    parser.add_argument('--out-dir', type=Path, default=Path(__file__).with_name('out'))
    parser.add_argument('--by', default='flagship-systems')
    parser.add_argument('--gate-dir', type=Path, default=None)
    parser.add_argument('--social-export', type=Path, default=None)
    parser.add_argument('--endpoints', default='', help='Optional comma-separated endpoint_ids to run')
    args = parser.parse_args()
    only = {x.strip() for x in args.endpoints.split(',') if x.strip()} or None
    receipt = run_harvest(
        grid_path=args.grid,
        out_dir=args.out_dir,
        sender_tag=args.by,
        gate_module_dir=args.gate_dir,
        social_export=args.social_export,
        only_endpoints=only,
    )
    print(json.dumps(receipt, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
