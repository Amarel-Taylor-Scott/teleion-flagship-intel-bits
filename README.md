# Teleion Flagship Public Intel Feed

Structured public knowledge graph feed (`graph/items.jsonl` and `graph/connections.jsonl`) indexing **3232 public bits** and **4180 typed connections** across flagship public research, reusable code nodes, and open-source directories:

- **TAEDRI Code Graph, Universal Node Graph & Reusable Code Nodes**: 23 atomic TAEDRI Python primitives, 70 core TaedriCodeGraph modules, compiler-admitted UNG nodepacks (`nodepack-registry` and `nodepacker`), 32 pure JSON-in/JSON-out UNG code-node functions (`ftprep`, `neardupe`, `repoprompt`, `shiftweight`, `stablerank`, `toolschema`, `verdictkit`), 211 AST-parsed stdlib toolkit modules (`agenttape`, `buildgate`, `effectgen`, `deterministic-loop-fence`, `toolgate`, `metamorph`, `mock-tool-registry`, `org-brain-generator`, `medallion-org-brain-kit`, `this-already-exists-dont-rebuild-it`, `aidevobserver-capability-fabric`, `claim-consistency-auditor`, `multihop-contradiction-verifier`, `skill-meta-linter`, `worldexplorer`), BrowserGraph, Interrogation Compiler, Polymodal 5W1H Ideation Graph Engine, and 30 novel standalone zero-dependency / numpy-only algorithm and agent tools (`bbstep`, `polyakstep`, `gapservo`, `backcheck`, `bootweight`, `indextune`, `bm25lite`, `codemap`, `cot-contracts`, `toolloop`, etc.).
- **Open Harness Hub Composable Agent Components**: 855 public YAML specifications covering model adapters, harness tools, pipeline processors, design patterns and anti-patterns, domain classifier rule packs, evaluation benchmarks, rubrics, composable review harnesses, synthetic datasets, and domain knowledge packs.
- **Authoritative Public Information Locations & Capability Patterns**: 240 curated official primary documentation hubs (NLM, CDC, FDA, NIST, OSHA, IRS, AWS, Google Cloud, Microsoft, Kubernetes, Model Context Protocol, OpenTelemetry, W3C, Schema.org, Stripe, GitHub), 9 ranked starting places, and 152 structured domain capability-action JSON pattern catalogs from `common-capability-actions`.
- **AI Developer, Image API, Inference Engine & Creative AI Directories**: 92 AI agent tools, 41 AI image generation APIs across 7 pricing tiers, 33 LLM inference engines, 19 commit-pinned upstream agent skills, startup cloud credit programs, posted federal grants, and 340+ creative AI / 3D / shader / audio repositories.
- **PACER, PIU-Bench, Migrant Worker Protection (DueCare) & OSS Red-Teaming**: PACER reference architecture and grids, PIU-Bench and Bad Investigator public archive counts and replay tables, 123 statutory migrant-worker protection rules (English, Spanish, Tagalog), JEV/JED counter-trafficking benchmarks, 64 Harmony Harness agent bundles, and 18 open Parquet/JSON engineering and safety datasets.

## Contents

- `graph/items.jsonl`: 3232 JSONL bits in Teleion Intel Format 2 (`title`, `text`, `link`, `kind`, `topic`, `level`, `at`, `short`, `categories`, `labels`, `other_names`, `asked_as`, `in_languages`, `attributes`, `connections`).
- `graph/connections.jsonl`: 4180 typed graph edges (`belongs_to`, `related_to`).
- `MANIFEST.json`: SHA-256 digests and per-kind / per-topic counts.
- `verify.py`: zero-dependency offline integrity check.

## Counts by Kind

| Kind | Count |
|---|---:|
| `tool` | 1259 |
| `code` | 486 |
| `reference` | 310 |
| `configuration` | 234 |
| `list` | 169 |
| `rule` | 123 |
| `skill` | 99 |
| `module` | 67 |
| `benchmark` | 65 |
| `specification` | 61 |
| `guide` | 60 |
| `dataset` | 57 |
| `program` | 54 |
| `api` | 41 |
| `paper` | 34 |
| `repository` | 30 |
| `fact` | 27 |
| `to_do` | 20 |
| `measurement` | 19 |
| `search_system` | 9 |
| `architecture` | 5 |
| `competition` | 2 |
| `test_set` | 1 |

## Verify Offline

```bash
python3 verify.py
```

## Public Scope

Every entry links to a public HTTPS source page and carries no private notes, personal details, keys, or sealed benchmark items. Published for open loading into any graph and vector database, including [intel.teleionlabs.com](https://intel.teleionlabs.com).
