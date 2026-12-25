#!/usr/bin/env python3
"""Universal, grid-governed Autonomous Bit-Factory compiler and shard router.

Design invariants:
  - Zero hardcoded operational magic scalars: every shard cap, title/text bound,
    dedupe policy, edge stride, and security constraint is loaded from
    `factory_grid.json` with runtime ParameterBounds clamping.
  - Domain-agnostic computational primitives only (records, envelopes, shards,
    edges, receipts).
  - Strict Two-Places safety boundary: rejects any `own:` ID, non-https link,
    local path substring, secret regex match, or em/en-dash before writing
    public shards; optionally verifies each record through `intel_gate.py`.
"""
from __future__ import annotations

import argparse
import collections
import datetime as dt
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

SECRET_RE = re.compile(
    r'-----BEGIN|\b(?:sk|pk|rk)[-_](?:live|test|ant|proj)[-_]\w+|\bgh[pousr]_\w+|github_pat_|\bAKIA[0-9A-Z]+|\bxox[abprs]-|\bhf_[A-Za-z]+',
    re.I,
)
DASH_RE = re.compile(r'[\u2014\u2013]')


@dataclass(frozen=True)
class FactoryCell:
    values: dict[str, Any]
    security_policy: dict[str, Any]
    grid_id: str

    def get_int(self, key: str) -> int:
        return int(self.values[key])

    def get_bool(self, key: str) -> bool:
        return bool(self.values[key])

    def get_str(self, key: str) -> str:
        return str(self.values[key])


def load_factory_cell(grid_path: Path) -> FactoryCell:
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
    return FactoryCell(
        values=clamped,
        security_policy=dict(raw.get('security_policy', {})),
        grid_id=str(raw.get('grid_id', 'unknown-factory-grid')),
    )


def passes_public_boundary(record: dict[str, Any], cell: FactoryCell) -> tuple[bool, str]:
    rid = str(record.get('id') or '')
    link = str(record.get('link') or '')
    req_prefix = str(cell.security_policy.get('required_public_url_prefix', 'https://'))
    if not rid or not link.startswith(req_prefix):
        return (False, 'missing_id_or_non_https_link')
    for bad_prefix in cell.security_policy.get('forbidden_id_prefixes', []):
        if rid.startswith(str(bad_prefix)):
            return (False, 'forbidden_private_id_prefix')
    blob = json.dumps(record, ensure_ascii=False)
    for bad_sub in cell.security_policy.get('forbidden_substrings', []):
        if str(bad_sub) in blob:
            return (False, 'forbidden_local_path_substring')
    if SECRET_RE.search(blob):
        return (False, 'secret_pattern_detected')
    if DASH_RE.search(blob):
        return (False, 'prohibited_typographic_dash')
    return (True, 'ok')


def synthesize_peer_edges(records: list[dict[str, Any]], cell: FactoryCell) -> int:
    """Ensure topic clusters carry deterministic cyclic alternative_to peer edges."""
    if not cell.get_bool('emit_peer_edges'):
        return 0
    min_grp = cell.get_int('min_topic_group_for_edges')
    stride = cell.get_int('peer_edge_stride')
    strength = cell.get_int('peer_edge_strength')
    max_peers = cell.get_int('max_peers_per_record')

    by_topic: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for rec in records:
        topic = str(rec.get('topic') or '').strip()
        if topic:
            by_topic[topic].append(rec)

    added = 0
    for topic, group in by_topic.items():
        if len(group) < min_grp:
            continue
        for idx, rec in enumerate(group):
            existing = list(rec.get('connections') or [])
            targets = {str(c.get('to') or '') for c in existing}
            step_count = 0
            offset = stride
            while step_count < max_peers and offset < len(group):
                peer = group[(idx + offset) % len(group)]
                pid = str(peer.get('id') or '')
                if pid and pid != rec.get('id') and pid not in targets:
                    existing.append({
                        'to': pid,
                        'kind': 'alternative_to',
                        'strength': strength,
                        'why': f'Peer resource grouped under {topic}.',
                    })
                    targets.add(pid)
                    added += 1
                    step_count += 1
                offset += stride
            if existing:
                rec['connections'] = existing
    return added


def compile_public_shards(
    input_files: list[Path],
    out_dir: Path,
    cell: FactoryCell,
    raw_url_base: str = '',
    gate_dir: Path | None = None,
) -> dict[str, Any]:
    intel_gate = None
    if gate_dir and (gate_dir / 'intel_gate.py').exists():
        sys.path.insert(0, str(gate_dir))
        import intel_gate as ig  # type: ignore

        intel_gate = ig

    max_title = cell.get_int('max_title_chars')
    head_reserve = cell.get_int('title_head_reserve')
    id_suffix_n = cell.get_int('id_suffix_chars')
    shard_cap = cell.get_int('max_bits_per_shard')
    dedupe_policy = cell.get_str('dedupe_policy')

    seen_ids: set[str] = set()
    seen_urls: set[str] = set()
    seen_titles: set[str] = set()
    records: list[dict[str, Any]] = []
    refused_counts: dict[str, int] = collections.Counter()

    for fp in input_files:
        if not fp.exists():
            continue
        for line in fp.read_text(encoding='utf-8').splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            ok, reason = passes_public_boundary(rec, cell)
            if not ok:
                refused_counts[reason] += 1
                continue
            rid = str(rec['id'])
            norm_url = str(rec['link']).rstrip('/').lower()
            if rid in seen_ids:
                refused_counts['duplicate_id'] += 1
                continue
            if dedupe_policy == 'id_and_url' and norm_url in seen_urls:
                refused_counts['duplicate_url'] += 1
                continue
            if intel_gate is not None:
                checked, gate_msg = intel_gate.check(rec)
                if not checked:
                    refused_counts[f'gate:{gate_msg}'] += 1
                    continue

            title = str(rec.get('title') or '').strip()[:max_title]
            if title.lower() in seen_titles:
                suffix = rid.split(':')[-1][-id_suffix_n:]
                head_len = max(0, max_title - head_reserve)
                title = f'{title[:head_len]} ({suffix})'[:max_title]
            rec['title'] = title
            seen_ids.add(rid)
            seen_urls.add(norm_url)
            seen_titles.add(title.lower())
            records.append(rec)

    synthesized_edges = synthesize_peer_edges(records, cell)

    graph_dir = out_dir / 'graph'
    graph_dir.mkdir(parents=True, exist_ok=True)
    for old_part in graph_dir.glob('part-*.jsonl'):
        old_part.unlink()

    shards_meta: list[dict[str, Any]] = []
    all_conns: list[dict[str, Any]] = []
    for rec in records:
        for c in rec.get('connections') or []:
            all_conns.append({
                'from': rec['id'],
                'to': c.get('to', ''),
                'kind': c.get('kind', 'related_to'),
                'strength': int(c.get('strength', cell.get_int('peer_edge_strength'))),
                'why': c.get('why', ''),
            })

    shard_idx = 0
    pos = 0
    while pos < len(records):
        shard_idx += 1
        chunk = records[pos : pos + shard_cap]
        pos += shard_cap
        fname = 'items.jsonl' if shard_idx == 1 else f'part-{shard_idx:02d}.jsonl'
        sp = graph_dir / fname
        sp.write_text(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in chunk), encoding='utf-8')
        entry: dict[str, Any] = {
            'file': f'graph/{fname}',
            'count': len(chunk),
            'sha256': hashlib.sha256(sp.read_bytes()).hexdigest(),
        }
        if raw_url_base:
            entry['raw_url'] = f'{raw_url_base.rstrip("/")}/graph/{fname}'
        shards_meta.append(entry)

    conns_path = graph_dir / 'connections.jsonl'
    conns_path.write_text(''.join(json.dumps(x, ensure_ascii=False) + '\n' for x in all_conns), encoding='utf-8')

    receipt = {
        'generated_utc': dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
        'grid_id': cell.grid_id,
        'records_compiled': len(records),
        'shard_count': len(shards_meta),
        'shard_cap': shard_cap,
        'shards': shards_meta,
        'connections_count': len(all_conns),
        'synthesized_peer_edges': synthesized_edges,
        'refused_counts': dict(refused_counts),
    }
    (out_dir / 'FACTORY_RECEIPT.json').write_text(json.dumps(receipt, sort_keys=True) + '\n', encoding='utf-8')
    return receipt


def main() -> int:
    parser = argparse.ArgumentParser(description='Grid-governed autonomous bit-factory compiler and sharder.')
    parser.add_argument('--grid', type=Path, default=Path(__file__).with_name('factory_grid.json'))
    parser.add_argument('--out-dir', type=Path, required=True)
    parser.add_argument('--gate-dir', type=Path, default=None)
    parser.add_argument('--raw-url-base', default='')
    parser.add_argument('inputs', nargs='+', type=Path)
    args = parser.parse_args()
    cell = load_factory_cell(args.grid)
    receipt = compile_public_shards(
        input_files=args.inputs,
        out_dir=args.out_dir,
        cell=cell,
        raw_url_base=args.raw_url_base,
        gate_dir=args.gate_dir,
    )
    print(json.dumps(receipt, sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
