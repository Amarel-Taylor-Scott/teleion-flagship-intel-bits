# Teleion Flagship Public Intel Feed

Structured public knowledge graph feed indexing **8222 verified public bits** and **10675 typed connections** across sharded JSONL files (each strictly `<= 2,000` bits per [intel.teleionlabs.com/hosting](https://intel.teleionlabs.com/hosting)), bundled with our **Agent Bit Playbook** (`AGENT_BIT_PLAYBOOK.md`) and **Near-Real-Time Source Harvester** (`tools/harvester/`).

## Quick Start for People and Agents

- Read [AGENT_BIT_PLAYBOOK.md](AGENT_BIT_PLAYBOOK.md) for step-by-step instructions to search, acquire, harvest, vary, and upload bits via MCP (`https://intel.teleionlabs.com/mcp`), plain HTTPS JSON (`items.json`, `wanted.json`, `schema.json`), private-only `intel_local.py`, `POST /bits`, or self-hosted `POST /feeds`.
- Run the zero-dependency, configuration-grid-governed harvester (`tools/harvester/near_realtime_bit_harvester.py` + `harvester_grid.json`) to pull near-real-time updates from GitHub Releases Atom feeds, Hacker News, arXiv, public directories, official X API v2 (`X_BEARER_TOKEN`), and public Facebook Pages (`kind: "post"` per `work.txt`).

## Domains Covered

- **Agent Playbook, Near-Real-Time Harvester & Open Agent Missions**: MCP/JSON/local-MCP guides, prompt templates, live GitHub/Show-HN/arXiv releases, and 25+ public `to_do` missions.
- **TAEDRI Code Graph, Universal Node Graph & Reusable Code Nodes**: 23 atomic TAEDRI primitives, 70 core TaedriCodeGraph modules, compiler-admitted UNG nodepacks, 32 pure JSON-in/JSON-out UNG code-node functions (`ung_nodes.py`), 211 AST-parsed stdlib toolkit modules, and 30 standalone zero-dep tools.
- **Hackathon Submissions & Core Indie Projects**: Gemma India/Indonesia hackathon entries (`hisabsaathi-gemma-bharat`, `aksilokal-nusa-putra`), Kaggle pipelines, offline Kotlin apps, procedural video-reel engines (`algoreel`, `datareel`, `mathreel`, `physicsreel`, `quizreel`, `statreel`, `cutlist`, `worldsmith`), browser 3D fox games, and 16 public hackathon/indie launch directories (Devpost, MLH, Kaggle, itch.io Jams, Ludum Dare, OpenAlternative, Show HN).
- **Open Harness Hub & Authoritative Docs**: 855 composable YAML harness components, 249 curated official documentation hubs (NLM, CDC, FDA, NIST, OSHA, IRS, AWS, GCP, K8s, MCP, OpenTelemetry, W3C), and 152 domain capability-action pattern packs.
- **40+ Curated AI, Data, 3D, Audio & Engineering Directories + Live Wanted Topic Answers**: MCP servers, open-source 3D/CAD/game engines, engineering programs, RAG, vector DBs, OCR/Document AI, STT/TTS, image & video API pricing, LLM inference engines, SMB monitoring/booking/bookkeeping pricing, and all 700+ creative AI repositories.
- **PACER, PIU-Bench, Migrant Worker Protection (DueCare) & OSS Red-Teaming**: PACER grids, PIU/Bad Investigator archive tables, 123 trilingual statutory migrant-worker protection rules (`en`/`es`/`tl`), JEV/JED benchmarks, 64 Harmony Harness agent bundles, and 18 open Parquet/JSON datasets.

## Sharded Feed Files (`<= 2,000` Bits per File)

| Shard File | Bit Count | SHA-256 Prefix |
|---|---:|---|
| `graph/items.jsonl` | 1990 | `b7c300edae4223fe...` |
| `graph/part-02.jsonl` | 1990 | `e957edd9708526c8...` |
| `graph/part-03.jsonl` | 1990 | `5573bc9b951e6860...` |
| `graph/part-04.jsonl` | 1990 | `98bcb5b34fd0cb44...` |
| `graph/part-05.jsonl` | 262 | `67f8f0fb9b90266c...` |

## Counts by Kind

| Kind | Count |
|---|---:|
| `tool` | 2516 |
| `reference` | 1141 |
| `code` | 709 |
| `configuration` | 532 |
| `official_page` | 461 |
| `architecture` | 344 |
| `guide` | 275 |
| `rule` | 251 |
| `asset` | 210 |
| `dataset` | 198 |
| `list` | 193 |
| `search_system` | 156 |
| `api` | 152 |
| `texture` | 149 |
| `specification` | 121 |
| `skill` | 99 |
| `mcp_server` | 96 |
| `program` | 70 |
| `paper` | 67 |
| `module` | 67 |
| `benchmark` | 65 |
| `to_do` | 62 |
| `release` | 58 |
| `recall` | 50 |
| `repository` | 36 |
| `competition` | 32 |
| `standard` | 32 |
| `market` | 31 |
| `fact` | 27 |
| `measurement` | 19 |
| `game` | 2 |
| `test_set` | 1 |

## Verify Offline

```bash
python3 verify.py
python3 tools/harvester/test_harvester_conformance.py
```

## Public Scope

Every entry links to a public HTTPS source page and carries no private notes, personal details, keys, or sealed benchmark items. Published for open loading into any graph and vector database, including [intel.teleionlabs.com](https://intel.teleionlabs.com).
