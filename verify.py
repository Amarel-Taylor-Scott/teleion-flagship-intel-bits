#!/usr/bin/env python3
"""Offline integrity verification for sharded graph/*.jsonl and connections.jsonl."""
import hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SECRET_RE = re.compile(r"-----BEGIN|\b(?:sk|pk|rk)[-_](?:live|test)_|\bgh[pousr]_\w{20,}|github_pat_|\bAKIA[0-9A-Z]{16}", re.I)

def main() -> int:
    manifest = json.loads((ROOT / "MANIFEST.json").read_text(encoding="utf-8"))
    conns_p = ROOT / "graph" / "connections.jsonl"
    assert hashlib.sha256(conns_p.read_bytes()).hexdigest() == manifest["connections_sha256"], "connections sha256 mismatch"
    conns = [json.loads(l) for l in conns_p.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(conns) == manifest["connections_count"], "connections count mismatch"

    seen = set()
    total = 0
    for sh in manifest["shards"]:
        sp = ROOT / sh["file"]
        assert hashlib.sha256(sp.read_bytes()).hexdigest() == sh["sha256"], f"sha256 mismatch in {sh['file']}"
        rows = [json.loads(l) for l in sp.read_text(encoding="utf-8").splitlines() if l.strip()]
        assert len(rows) == sh["count"], f"count mismatch in {sh['file']}"
        assert len(rows) <= 2000, f"shard exceeds 2000-bit /hosting limit: {sh['file']} ({len(rows)})"
        for it in rows:
            assert it["id"] not in seen, f"duplicate id {it['id']}"
            seen.add(it["id"])
            assert it["link"].startswith("https://"), f"non-https link {it['link']}"
            assert not it["id"].startswith("own:"), f"private id {it['id']}"
            blob = json.dumps(it, ensure_ascii=False)
            assert not SECRET_RE.search(blob), f"secret pattern in {it['id']}"
            assert "/home/username/" not in blob and "file:///home/" not in blob, f"local home path in {it['id']}"
            assert "\u2014" not in blob and "\u2013" not in blob, f"em/en-dash in {it['id']}"
        total += len(rows)
    assert total == manifest["items_count"], "total items count mismatch"
    print(f"OK: verified {total} public bits across {len(manifest['shards'])} shards (<= 2000/file) and {len(conns)} typed connections.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
