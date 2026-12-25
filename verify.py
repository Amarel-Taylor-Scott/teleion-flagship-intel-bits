#!/usr/bin/env python3
"""Offline integrity verification for graph/items.jsonl and graph/connections.jsonl."""
import hashlib, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SECRET_RE = re.compile(r"-----BEGIN|\b(?:sk|pk|rk)[-_](?:live|test)_|\bgh[pousr]_\w{20,}|github_pat_|\bAKIA[0-9A-Z]{16}", re.I)

def main() -> int:
    manifest = json.loads((ROOT / "MANIFEST.json").read_text(encoding="utf-8"))
    items_p = ROOT / "graph" / "items.jsonl"
    conns_p = ROOT / "graph" / "connections.jsonl"
    assert hashlib.sha256(items_p.read_bytes()).hexdigest() == manifest["items_sha256"], "items sha256 mismatch"
    assert hashlib.sha256(conns_p.read_bytes()).hexdigest() == manifest["connections_sha256"], "connections sha256 mismatch"
    items = [json.loads(l) for l in items_p.read_text(encoding="utf-8").splitlines() if l.strip()]
    conns = [json.loads(l) for l in conns_p.read_text(encoding="utf-8").splitlines() if l.strip()]
    assert len(items) == manifest["items_count"], "items count mismatch"
    assert len(conns) == manifest["connections_count"], "connections count mismatch"
    seen = set()
    for it in items:
        assert it["id"] not in seen, f"duplicate id {it['id']}"
        seen.add(it["id"])
        assert it["link"].startswith("https://"), f"non-https link {it['link']}"
        assert not it["id"].startswith("own:"), f"private id {it['id']}"
        blob = json.dumps(it, ensure_ascii=False)
        assert not SECRET_RE.search(blob), f"secret pattern in {it['id']}"
        assert "/home/" not in blob, f"local home path in {it['id']}"
    print(f"OK: verified {len(items)} public bits and {len(conns)} typed connections.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
