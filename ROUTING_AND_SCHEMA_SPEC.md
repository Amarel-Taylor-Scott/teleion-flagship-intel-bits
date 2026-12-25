# Public Knowledge Graph, Multi-Layer Routing & Schema Specification

This document describes the public architecture, sharded feed layout, evaluation suite, and proposed routing schema maintained in `Amarel-Taylor-Scott/teleion-flagship-intel-bits` for open loading into any graph and vector database, including [intel.teleionlabs.com](https://intel.teleionlabs.com).

## 1. Two-Layer Data & Isolation Boundary

- **Shared Public Layer (This Repository & `intel.teleionlabs.com`):** Holds only already-public facts, tools, official documentation hubs, open datasets, research papers, formal theorems, standards, and universal capability metadata. Every record has a live public `https://` source link, passes `intel_gate.py`, and carries zero private personal details, credentials, or tenant data.
- **Private Tenant Layer (Strictly Isolated Per Organization):** Individual user or company facts, internal files, private routing preferences, daily spend ceilings, and learned outcome weights stay strictly inside each organization's private workspace. Shared public nodes never store private user preferences.

## 2. Proposed Routing & Problem-Solution Schema (`tools/routing_engine/routing_schema_meanings.jsonl`)

To enable fast, low-cost, self-improving routing across deterministic tools, micro models, intermediary models, frontier models, and human gates, we propose **6 orthogonal connection kinds** and **7 capability attributes** to complement the standing living schema (`belongs_to`, `related_to`, `near`, `alternative_to`, `built_on`, `same_as`, `links_to`, `newer_than`, `disagrees_with`):

### Connection Kinds
| Connection Kind | Plain-English Meaning |
|---|---|
| `solves` | fixes or answers this problem or situation |
| `escalates_to` | hands off to a stronger or costlier layer when confidence is below threshold |
| `fallback_for` | takes over when the primary tool or source is offline or unavailable |
| `fails_when` | names a tested failure condition or dead end |
| `verified_by` | backed by a measured test, benchmark, or formal proof |
| `improves_on` | measured improvement over an older method or baseline |

### Capability Attributes
| Attribute | Value Type | Allowed Values / Meaning |
|---|---|---|
| `execution_layer` | text | `deterministic_tool`, `micro_model`, `intermediary_model`, `frontier_model`, `onion_layer`, `human_gate` |
| `determinism` | text | `pure_deterministic`, `seeded_reproducible`, `stochastic` |
| `cost_band` | text | `zero_dollar`, `sub_cent`, `standard`, `heavy` |
| `latency_band` | text | `sub_10ms`, `sub_100ms`, `sub_1s`, `multi_second` |
| `offline_capable` | yes_no | whether it runs locally without internet access |
| `improves_via` | text | `static`, `benchmark_eval`, `grid_auto_expand`, `feedback_loop` |
| `preference_axes` | text | user preference dimensions this node optimizes for (`speed`, `low_cost`, `offline_privacy`, `formal_proof`, `plain_language`, `depth`, `multilingual`) |

## 3. Preference-Aware Multi-Layer Routing (`tools/routing_engine/`)

`tools/routing_engine/preference_router.py` (governed by `routing_grid.json` with zero hardcoded magic numbers) routes any problem across a shared capability graph using a private per-tenant preference overlay:

1. **Filter by tenant constraints:** Enforce `max_cost_band`, `max_latency_band`, and `require_offline`.
2. **Score with analog confidence (`0..100`):** Start from each node's base confidence `level`, add bonuses for `pure_deterministic` (when preferred), direct `solves` edges, `verified_by` benchmark/proof links, matching `preference_axes`, and tenant-local `learned_node_boosts`; subtract penalty for any active `fails_when` boundary condition.
3. **Deterministic-first execution with explicit escalation:** Prefer the lowest-cost, fastest layer (`deterministic_tool` -> `micro_model` -> `intermediary_model` -> `frontier_model` -> `human_gate`) meeting `usable_confidence_floor` (default `70`), and return the cycle-free `escalates_to` chain if escalation is needed.

## 4. Bundled Zero-Dependency Tooling & Conformance Gates

All bundled tools use pure Python stdlib, declarative JSON configuration grids, and automated AST conformance tests (`ZeroHardcodedValuesAstGate` + `DomainAgnosticNamingGate`):

```bash
python3 verify.py
python3 tools/harvester/test_harvester_conformance.py
python3 tools/bit_factory/test_factory_conformance.py
python3 tools/retrieval_bench/test_bench_conformance.py
python3 tools/routing_engine/test_router_conformance.py
python3 directories/agent-search-engines/test_directory.py
```

- `tools/harvester/` (Harvester Grid v4): 24 live public endpoints (GitHub Atom, Devpost, Federal Register, Socrata 311, PyPI, npm, Show HN, arXiv, Lobste.rs, OpenAlex multilingual, GitLab, Zenodo, F-Droid, Crates.io) plus sanctioned opt-in X API v2 and public Facebook Page templates.
- `tools/bit_factory/` (Autonomous Bit-Factory v4): Public boundary scrubber, title disambiguator, cyclic `alternative_to` edge synthesizer, and `<= 1,990`-bit sharder.
- `tools/retrieval_bench/`: Reproducible 60-question unseen live retrieval benchmark (`eval_intel_retrieval.py` + `bench_grid.json`).
- `tools/routing_engine/`: Preference-aware multi-layer router (`preference_router.py` + `routing_grid.json` + `routing_schema_meanings.jsonl`).
- `directories/agent-search-engines/`: 132 global/multilingual search engines across 4 anti-echo-chamber quadrants, `query_planner.py`, `live_multilingual_probe.py`, and `MULTILINGUAL_SEARCH_GUIDE.md`.

## 5. Sharded Feed Architecture (`<= 2,000` Bits per File)

Per [intel.teleionlabs.com/hosting](https://intel.teleionlabs.com/hosting), every JSONL shard stays strictly at or below `1,990` records (`graph/items.jsonl`, `graph/part-02.jsonl`, ...), indexed by SHA-256 checksums in `MANIFEST.json` alongside typed edges in `graph/connections.jsonl`.
