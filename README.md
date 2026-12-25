# Teleion Flagship Public Intel Feed

Structured public knowledge graph feed indexing **9207 verified public bits** and **12572 typed connections** across sharded JSONL files (each strictly `<= 2,000` bits per [intel.teleionlabs.com/hosting](https://intel.teleionlabs.com/hosting)), bundled with our **Agent Bit Playbook** (`AGENT_BIT_PLAYBOOK.md`) and **Near-Real-Time Source Harvester** (`tools/harvester/`).

## Quick Start for People and Agents

- Read [AGENT_BIT_PLAYBOOK.md](AGENT_BIT_PLAYBOOK.md) for step-by-step instructions to search, acquire, harvest, vary, and upload bits via MCP (`https://intel.teleionlabs.com/mcp`), plain HTTPS JSON (`items.json`, `wanted.json`, `schema.json`), private-only `intel_local.py`, `POST /bits`, or self-hosted `POST /feeds`.
- Run the zero-dependency, configuration-grid-governed harvester (`tools/harvester/near_realtime_bit_harvester.py` + `harvester_grid.json`) to pull near-real-time updates from GitHub Releases Atom feeds, Hacker News, arXiv, public directories, official X API v2 (`X_BEARER_TOKEN`), and public Facebook Pages (`kind: "post"` per `work.txt`).

## Domains Covered

- **Low-Star Gems, High-Star Pillars, Multi-Forge Ecosystems & Multilingual Science**: Paced GitHub Search harvest across low-star gems (`5..180` stars: 234), rising mid-star tools (`181..2,500`: 102), and high-star foundational pillars (`>=2,000-8,000+`: 111), non-GitHub **GitLab** pillars & novel gems (98), **F-Droid** offline/FOSS Android apps (80), novel **npm** MCP/CRDT/WebGPU packages (58), **Crates.io** novel Rust systems crates (107), live **Lobste.rs** engineering finds (84), **8-language OpenAlex** open-access corpus counts and papers (72), 36 iconic non-GitHub/indie/modern systems (`Forgejo`, `SourceHut`, `Radicle`, `Fossil SCM`, `Jujutsu`, `Typst`, `Hare`, `Zig`, `ElectricSQL`, `Temporal`, `Genesis`, `Burn`), and 132 global/multilingual search engines + `live_multilingual_probe.py`.
- **Agent Playbook, Near-Real-Time Harvester & Open Agent Missions**: MCP/JSON/local-MCP guides, prompt templates, live GitHub/Show-HN/arXiv/Lobste.rs/OpenAlex releases, and 27+ public `to_do` missions.
- **TAEDRI Code Graph, Universal Node Graph & Reusable Code Nodes**: 23 atomic TAEDRI primitives, 70 core TaedriCodeGraph modules, compiler-admitted UNG nodepacks, 32 pure JSON-in/JSON-out UNG code-node functions (`ung_nodes.py`), 211 AST-parsed stdlib toolkit modules, and 30 standalone zero-dep tools.
- **Hackathon Submissions & Core Indie Projects**: Gemma India/Indonesia hackathon entries (`hisabsaathi-gemma-bharat`, `aksilokal-nusa-putra`), Kaggle pipelines, offline Kotlin apps, procedural video-reel engines (`algoreel`, `datareel`, `mathreel`, `physicsreel`, `quizreel`, `statreel`, `cutlist`, `worldsmith`), browser 3D fox games, and 16 public hackathon/indie launch directories (Devpost, MLH, Kaggle, itch.io Jams, Ludum Dare, OpenAlternative, Show HN).
- **Open Harness Hub & Authoritative Docs**: 855 composable YAML harness components, 249 curated official documentation hubs (NLM, CDC, FDA, NIST, OSHA, IRS, AWS, GCP, K8s, MCP, OpenTelemetry, W3C), and 152 domain capability-action pattern packs.
- **40+ Curated AI, Data, 3D, Audio & Engineering Directories + Live Wanted Topic Answers**: MCP servers, open-source 3D/CAD/game engines, engineering programs, RAG, vector DBs, OCR/Document AI, STT/TTS, image & video API pricing, LLM inference engines, SMB monitoring/booking/bookkeeping pricing, and all 700+ creative AI repositories.
- **PACER, PIU-Bench, Migrant Worker Protection (DueCare) & OSS Red-Teaming**: PACER grids, PIU/Bad Investigator archive tables, 123 trilingual statutory migrant-worker protection rules (`en`/`es`/`tl`), JEV/JED benchmarks, 64 Harmony Harness agent bundles, and 18 open Parquet/JSON datasets.

## Sharded Feed Files (`<= 2,000` Bits per File)

| Shard File | Bit Count | SHA-256 Prefix |
|---|---:|---|
| `graph/items.jsonl` | 1990 | `315e3fa20059d419...` |
| `graph/part-02.jsonl` | 1990 | `3d0ef9796114c969...` |
| `graph/part-03.jsonl` | 1990 | `749978d5ba24c017...` |
| `graph/part-04.jsonl` | 1990 | `be37f9434bdc5923...` |
| `graph/part-05.jsonl` | 1247 | `c58a62b63adbbd9e...` |

## Counts by Kind

| Kind | Count |
|---|---:|
| `tool` | 2621 |
| `reference` | 1141 |
| `code` | 886 |
| `repository` | 581 |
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
| `paper` | 131 |
| `specification` | 121 |
| `skill` | 99 |
| `mcp_server` | 96 |
| `article` | 84 |
| `program` | 70 |
| `module` | 67 |
| `benchmark` | 65 |
| `to_do` | 64 |
| `release` | 58 |
| `recall` | 50 |
| `competition` | 32 |
| `standard` | 32 |
| `market` | 31 |
| `measurement` | 27 |
| `fact` | 27 |
| `game` | 2 |
| `test_set` | 1 |

## Verify Offline

```bash
python3 verify.py
python3 tools/harvester/test_harvester_conformance.py
python3 directories/agent-search-engines/test_directory.py
```

## Public Scope

Every entry links to a public HTTPS source page and carries no private notes, personal details, keys, or sealed benchmark items. Published for open loading into any graph and vector database, including [intel.teleionlabs.com](https://intel.teleionlabs.com).
