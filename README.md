# Teleion Flagship Public Intel Feed

Structured public knowledge graph feed (`graph/items.jsonl` and `graph/connections.jsonl`) indexing **1029 public bits** and **1150 typed connections** across five flagship public research and open-source domains:

- **PACER Adaptive Architecture**: reference specs, configuration grids, Way A / Way B / Hybrid modules, ACH safety verifier, and Q4-I2-DP micro-benchmark.
- **PIU-Bench and Bad Investigator**: public archive counts, red-team score replay tables, BM25 and TF-IDF retrieval baselines, MatrixBench 5-Axis Harbor, and Evaluation Evidence Kit skills.
- **Migrant Worker Protection and DueCare**: 123 statutory migrant-worker protection rules (with English, Spanish, and Tagalog query variations), JEV and JED counter-trafficking benchmark tables, DueCare Research evaluation counts, and DueCare Journey Android.
- **OSS Red-Teaming and AI Agent Security**: curated guardrails, prompt-injection detectors, LLM evaluation harnesses, 64 preconfigured Harmony Harness task agent bundles, deterministic loop-fence primitives, and public Kaggle security benchmarks.
- **Open Datasets, Funding Programs, and AI Tool Directories**: 18 open engineering and safety Parquet/JSON datasets, 7 empirical telemetry files, startup cloud credit programs, posted federal grants, and curated AI developer tool catalogs.

## Contents

- `graph/items.jsonl`: 1029 JSONL bits in Teleion Intel Format 2 (`title`, `text`, `link`, `kind`, `topic`, `level`, `at`, `short`, `categories`, `labels`, `other_names`, `asked_as`, `in_languages`, `attributes`, `connections`).
- `graph/connections.jsonl`: 1150 typed graph edges (`belongs_to`, `related_to`).
- `MANIFEST.json`: SHA-256 digests and per-kind / per-topic counts.
- `verify.py`: zero-dependency offline integrity check.

## Counts by Kind

| Kind | Count |
|---|---:|
| `tool` | 628 |
| `rule` | 123 |
| `skill` | 67 |
| `program` | 54 |
| `paper` | 34 |
| `repository` | 30 |
| `fact` | 27 |
| `measurement` | 19 |
| `dataset` | 18 |
| `to_do` | 11 |
| `configuration` | 6 |
| `guide` | 4 |
| `architecture` | 4 |
| `competition` | 2 |
| `test_set` | 1 |
| `list` | 1 |

## Verify Offline

```bash
python3 verify.py
```

## Public Scope

Every entry links to a public HTTPS source page and carries no private notes, personal details, keys, or sealed benchmark items. Published for open loading into any graph and vector database, including [intel.teleionlabs.com](https://intel.teleionlabs.com).
