# Agent Search Engines & Multilingual Discovery Directory

Curated open-source directory of **132 diverse global, regional, independent, academic, patent, legal, code, open-data, and archive search engines** across **18 locales**, paired with a zero-dependency **4-Quadrant Multi-Locale Query Planner CLI** (`query_planner.py` + `search_grid.json`) and a complete [Multilingual Search Guide](MULTILINGUAL_SEARCH_GUIDE.md).

## Why This Exists

AI agents that search only English-language US Google or Bing inherit a narrow SEO echo chamber. This directory equips agents to diversify discovery across four independent quadrants:

1. **Independent & Non-Commercial Web Indexes** (`independent_web`): Mojeek, Marginalia Search, Brave Search, SearXNG, Stract, YaCy, Wiby, Kagi, Qwant, MetaGer, DuckDuckGo, Yep, Exa, Tavily, Jina.
2. **Regional & Native-Language National Engines** (`regional_locale`): Yahoo! Japan, J-STAGE, CiNii, Qiita, Zenn, Naver, Daum, KCI, Baidu, Sogou, 360, Gitee, Seznam.cz, BASE, HAL France, Gallica, EUR-Lex (24 languages), CORDIS, Yandex, CyberLeninka, SciELO, Redalyc, Dialnet, Coc Coc, Garuda, Neliti, LawPhil, Official Gazette PH, Shodhganga, AJOL, Dados.gov.br, Datos.gob.mx, Data.gov.in, openAFRICA, Saudi Open Data.
3. **Primary Academic, Patent, Legal & Open-Data APIs** (`primary_academic_gov`): OpenAlex (native `language:` filter), Semantic Scholar, arXiv, bioRxiv, Crossref, CORE, PubMed, Europe PMC, DBLP, Lens.org, Google Patents, Espacenet, WIPO PATENTSCOPE, Zenodo, NASA NTRS, DOE OSTI, IETF, W3C, NIST, CourtListener, CanLII, BAILII, AustLII, Federal Register, SEC EDGAR, OpenCorporates, USAspending, Data.gov, data.europa.eu, Socrata ODN, World Bank, FRED, OECD, Harvard Dataverse, Kaggle, Hugging Face Hub.
4. **Web Archives, Knowledge Graphs, Code, Security & Media Search** (`archive_code_community`): Common Crawl CDX API, Wayback Machine CDX API, GDELT DOC 2.0 (100+ languages), Wikidata SPARQL, OpenStreetMap Nominatim/Overpass, Sourcegraph, grep.app, GitHub Code Search, Searchcode, Deps.dev, Libraries.io, PyPI, npm, Crates.io, pkg.go.dev, Homebrew Formulae, OSV.dev, NVD, CISA KEV, Shodan, Censys, crt.sh, Openverse, Wikimedia Commons, Freesound, Poly Haven, Godot Asset Library, Internet Archive, HN Algolia, Lobste.rs, Devpost API, OpenAlternative, AlternativeTo, itch.io.

## Quick Start (Pure Python Stdlib, Zero Dependencies)

```bash
python3 main.py stats
python3 main.py locales
python3 main.py list --quadrant regional_locale
python3 main.py list --locale ja-JP
python3 main.py plan "migrant worker recruitment regulations" --locales en-US,tl-PH,id-ID,es-419
python3 live_multilingual_probe.py "deterministic simulation" --locales en-US,de-DE,es-419
python3 test_directory.py
```

## Intel Graph Feed Ready

`graph/items.jsonl` ships in Teleion Intel Format 2 (`<= 2,000` bits) ready for direct loading or registration at [https://intel.teleionlabs.com/feeds](https://intel.teleionlabs.com/feeds).

## License

MIT License
