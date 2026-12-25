#!/usr/bin/env python3
"""Generate catalog/search_engines.json, graph/items.jsonl (inside the standalone
agent-search-engines-directory repo), AND pub_22_global_search_engines_and_multilingual.jsonl
for live placement on https://intel.teleionlabs.com.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, '/home/username/agent-coordination/teleion_labs_direction/tools/intel')
import intel_gate  # type: ignore

REPO_DIR = Path(__file__).resolve().parent
LANE = REPO_DIR.parent
OUT_CATALOG = REPO_DIR / 'catalog' / 'search_engines.json'
OUT_REPO_GRAPH = REPO_DIR / 'graph' / 'items.jsonl'
OUT_LANE_PUB = LANE / 'pub_22_global_search_engines_and_multilingual.jsonl'
TODAY = '2026-12-25'
BY = 'flagship-systems'
MOUNT_BASE = 'https://github.com/Amarel-Taylor-Scott/teleion-flagship-intel-bits/blob/main/directories/agent-search-engines'

# (id, name, quadrant, category, locales, url, query_url_template, has_api, independent_index, free_tier, description)
ENGINES: list[tuple] = [
    # === QUADRANT 1: Independent Web Indexes, Privacy & Metasearch Engines (18) ===
    ('mojeek', 'Mojeek', 'independent_web', 'independent_index', ['global', 'en-US', 'en-GB'], 'https://www.mojeek.com/', 'https://www.mojeek.com/search?q={q}', True, True, True,
     'Independent UK-based search engine running its own web crawler and multi-billion-page index without relying on Google or Bing results, plus a paid JSON search API.'),
    ('marginalia', 'Marginalia Search', 'independent_web', 'indie_web_index', ['global', 'en-US'], 'https://search.marginalia.nu/', 'https://search.marginalia.nu/search?query={q}', True, True, True,
     'Open-source independent search engine favoring small, text-heavy, non-commercial indie blogs, documentation, and personal technical sites while downranking ad/tracker-heavy SEO pages.'),
    ('brave-search', 'Brave Search', 'independent_web', 'independent_index', ['global', 'en-US', 'ja-JP', 'de-DE', 'fr-FR', 'es-ES', 'pt-BR'], 'https://search.brave.com/', 'https://search.brave.com/search?q={q}', True, True, True,
     'Independent web search index built from scratch with zero Google/Bing fallback, exposing an official Search API supporting search_lang and country locale parameters and a free monthly query tier.'),
    ('searxng', 'SearXNG', 'independent_web', 'metasearch', ['global', 'en-US', 'de-DE', 'fr-FR', 'es-ES', 'ja-JP', 'pt-BR', 'zh-CN'], 'https://github.com/searxng/searxng', 'https://docs.searxng.org/', True, False, True,
     'Open-source AGPL self-hostable metasearch engine aggregating 70+ web, academic, news, code, and regional search engines with configurable JSON output and per-locale fan-out.'),
    ('stract', 'Stract', 'independent_web', 'independent_index', ['global', 'en-US'], 'https://stract.com/', 'https://stract.com/search?q={q}', True, True, True,
     'Open-source independent web search engine with transparent ranking optics allowing users and agents to customize domain boosts, opt-outs, and open index queries.'),
    ('yacy', 'YaCy Peer-to-Peer Search', 'independent_web', 'decentralized_p2p', ['global', 'en-US', 'de-DE'], 'https://yacy.net/', 'https://yacy.net/', True, True, True,
     'Free open-source decentralized peer-to-peer search engine and local intranet crawler exposing JSON/XML search endpoints without a central ranking gatekeeper.'),
    ('wiby', 'Wiby Classic Web Search', 'independent_web', 'indie_web_index', ['global', 'en-US'], 'https://wiby.me/', 'https://wiby.me/?q={q}', False, True, True,
     'Curated independent search engine indexing classic, lightweight, ad-free HTML hobbyist, technical, and educational pages across the small web.'),
    ('kagi', 'Kagi Search', 'independent_web', 'curated_search', ['global', 'en-US', 'de-DE', 'fr-FR', 'ja-JP'], 'https://kagi.com/', 'https://kagi.com/search?q={q}', True, True, False,
     'Ad-free paid search engine combining its own Teclis non-commercial index with custom Lenses, domain downranking, region switching, and Search/Enrichment APIs.'),
    ('qwant', 'Qwant', 'independent_web', 'privacy_eu', ['fr-FR', 'de-DE', 'es-ES', 'en-US', 'eu'], 'https://www.qwant.com/', 'https://www.qwant.com/?q={q}&l={lang}', False, False, True,
     'French/European privacy-focused search engine with strong French and EU regional coverage and explicit locale selection.'),
    ('ecosia', 'Ecosia', 'independent_web', 'privacy_eu', ['de-DE', 'en-US', 'fr-FR', 'es-ES', 'global'], 'https://www.ecosia.org/', 'https://www.ecosia.org/search?q={q}', False, False, True,
     'Berlin-based search engine supporting multi-country regional switches and dedicating search revenue to reforestation projects.'),
    ('metager', 'MetaGer', 'independent_web', 'metasearch', ['de-DE', 'en-US', 'es-ES'], 'https://metager.org/', 'https://metager.org/meta/meta.ger3?eingabe={q}', False, False, True,
     'German non-profit open-source metasearch engine combining multiple indexes with strong German-language coverage and anonymous proxy opening.'),
    ('swisscows', 'Swisscows', 'independent_web', 'privacy_eu', ['de-DE', 'fr-FR', 'en-US'], 'https://swisscows.com/', 'https://swisscows.com/en/web?query={q}', False, False, True,
     'Swiss privacy-oriented semantic search engine hosted in Switzerland with strong DACH (Germany, Austria, Switzerland) coverage.'),
    ('duckduckgo', 'DuckDuckGo', 'independent_web', 'privacy_search', ['global', 'en-US', 'de-DE', 'fr-FR', 'es-ES', 'ja-JP', 'pt-BR'], 'https://duckduckgo.com/', 'https://duckduckgo.com/?q={q}&kl={region}-{lang}', True, False, True,
     'Privacy search engine supporting 50+ explicit region-language codes via the kl parameter (e.g. jp-jp, de-de, br-pt, ph-en) plus an Instant Answer JSON API.'),
    ('startpage', 'Startpage', 'independent_web', 'privacy_search', ['global', 'en-US', 'nl-NL', 'de-DE'], 'https://www.startpage.com/', 'https://www.startpage.com/sp/search?query={q}', False, False, True,
     'Dutch privacy search proxy delivering unpersonalized web results without user profile tracking or bubble-filter drift.'),
    ('yep', 'Yep Search (Ahrefs)', 'independent_web', 'independent_index', ['global', 'en-US'], 'https://yep.com/', 'https://yep.com/web?q={q}', False, True, True,
     'Independent web search engine powered by the AhrefsBot crawler index, providing an alternative ranking signal outside Google and Bing.'),
    ('exa-search', 'Exa Neural Search API', 'independent_web', 'agent_search_api', ['global', 'en-US'], 'https://exa.ai/', 'https://exa.ai/', True, True, True,
     'Neural embedding web search engine and contents API built specifically for AI agents to find semantically similar pages, papers, companies, and repositories.'),
    ('tavily-search', 'Tavily Agent Search API', 'independent_web', 'agent_search_api', ['global', 'en-US'], 'https://tavily.com/', 'https://tavily.com/', True, False, True,
     'AI-agent search and extraction REST API returning clean ranked snippets, raw content, and domain-filtered answers with free monthly research credits.'),
    ('jina-search', 'Jina Search and Reader (s.jina.ai / r.jina.ai)', 'independent_web', 'agent_search_api', ['global', 'en-US', 'zh-CN'], 'https://jina.ai/reader/', 'https://s.jina.ai/{q}', True, False, True,
     'Agent-friendly web search and URL-to-Markdown conversion endpoints turning live web search results and pages into clean LLM-ready Markdown.'),

    # === QUADRANT 2: Regional & Non-English National Search Engines & Knowledge Hubs (36) ===
    ('yahoo-japan', 'Yahoo! JAPAN Search', 'regional_locale', 'regional_web', ['ja-JP', 'ja'], 'https://search.yahoo.co.jp/', 'https://search.yahoo.co.jp/search?p={q}', False, False, True,
     'Leading Japanese-language consumer and local business search portal surfacing domestic Japanese companies, municipal notices, and local product pricing.'),
    ('j-stage', 'J-STAGE (Japan Science and Technology Agency)', 'regional_locale', 'regional_academic', ['ja-JP', 'ja', 'en-US'], 'https://www.jstage.jst.go.jp/', 'https://www.jstage.jst.go.jp/result/global/-char/en?globalSearchKey={q}', True, True, True,
     'Official Japanese open-access electronic journal platform hosting millions of Japanese and English peer-reviewed science, engineering, and medical papers with open metadata APIs.'),
    ('cinii-research', 'CiNii Research (NII Japan)', 'regional_locale', 'regional_academic', ['ja-JP', 'ja', 'en-US'], 'https://cir.nii.ac.jp/', 'https://cir.nii.ac.jp/all?q={q}', True, True, True,
     'National Institute of Informatics (Japan) unified research search engine indexing Japanese papers, datasets, doctoral dissertations, and research grants with OpenSearch API.'),
    ('ndl-digital', 'National Diet Library Digital Collections (Japan)', 'regional_locale', 'regional_archive', ['ja-JP', 'ja'], 'https://dl.ndl.go.jp/', 'https://dl.ndl.go.jp/search/searchResult?keyword={q}', True, True, True,
     'Official Japanese National Diet Library digital archive providing SRU/OpenSearch API access to digitized books, statutes, government publications, and historical archives.'),
    ('qiita', 'Qiita (Japanese Engineering Knowledge Hub)', 'regional_locale', 'regional_dev', ['ja-JP', 'ja'], 'https://qiita.com/', 'https://qiita.com/search?q={q}', True, True, True,
     'Major Japanese developer technical article platform with a public REST API covering practical Japanese software, cloud, and AI engineering writeups.'),
    ('zenn', 'Zenn (Japanese Developer Technical Books & Articles)', 'regional_locale', 'regional_dev', ['ja-JP', 'ja'], 'https://zenn.dev/', 'https://zenn.dev/search?q={q}', False, True, True,
     'Modern Japanese software engineering publication hub indexing deep technical guides, open-source architecture notes, and developer books in Japanese.'),
    ('naver', 'Naver Search & Naver Open API (South Korea)', 'regional_locale', 'regional_web', ['ko-KR', 'ko'], 'https://www.naver.com/', 'https://search.naver.com/search.naver?query={q}', True, True, True,
     'Dominant South Korean independent search engine indexing Korean blogs, cafes, encyclopedias, shopping, news, and academic entries, with an official Open API.'),
    ('daum', 'Daum Search (Kakao, South Korea)', 'regional_locale', 'regional_web', ['ko-KR', 'ko'], 'https://www.daum.net/', 'https://search.daum.net/search?q={q}', True, True, True,
     'Major South Korean web, news, and knowledge search portal offering an alternative Korean index alongside Naver and Kakao Open Search APIs.'),
    ('kci-korea', 'KCI (Korea Citation Index)', 'regional_locale', 'regional_academic', ['ko-KR', 'ko', 'en-US'], 'https://www.kci.go.kr/', 'https://www.kci.go.kr/kciportal/po/search/poArtiSearList.kci', True, True, True,
     'Official National Research Foundation of Korea academic journal and citation database indexing Korean scholarly papers with English abstracts.'),
    ('riss-korea', 'RISS (Research Information Sharing Service, Korea)', 'regional_locale', 'regional_academic', ['ko-KR', 'ko'], 'https://www.riss.kr/', 'https://www.riss.kr/search/Search.do?query={q}', False, True, True,
     'South Korean university consortium search engine covering Korean theses, dissertations, academic monographs, and domestic journal articles.'),
    ('baidu', 'Baidu Search (China)', 'regional_locale', 'regional_web', ['zh-CN', 'zh'], 'https://www.baidu.com/', 'https://www.baidu.com/s?wd={q}', False, True, True,
     'Largest Simplified Chinese independent web search engine covering Chinese tech documentation, Baidu Baike, domestic enterprises, and regulatory bulletins.'),
    ('sogou', 'Sogou Search (China)', 'regional_locale', 'regional_web', ['zh-CN', 'zh'], 'https://www.sogou.com/', 'https://www.sogou.com/web?query={q}', False, True, True,
     'Chinese search engine offering distinct Simplified Chinese web, encyclopedia, and public article search coverage outside Baidu.'),
    ('so-360', '360 Search / So.com (China)', 'regional_locale', 'regional_web', ['zh-CN', 'zh'], 'https://www.so.com/', 'https://www.so.com/s?q={q}', False, True, True,
     'Independent Chinese web search index providing secondary verification for Simplified Chinese software, enterprise, and documentation searches.'),
    ('gitee', 'Gitee (Chinese Open-Source Code Search)', 'regional_locale', 'regional_code', ['zh-CN', 'zh'], 'https://gitee.com/', 'https://so.gitee.com/?q={q}', True, True, True,
     'Major Chinese Git code hosting and open-source repository search engine surfacing domestic Chinese AI models, embedded firmware, and industrial software projects.'),
    ('ndltd-taiwan', 'NDLTD Taiwan (National Digital Library of Theses)', 'regional_locale', 'regional_academic', ['zh-TW', 'zh', 'en-US'], 'https://ndltd.ncl.edu.tw/', 'https://ndltd.ncl.edu.tw/', False, True, True,
     'Official Taiwan National Central Library database indexing Traditional Chinese and English master theses and doctoral dissertations across Taiwanese universities.'),
    ('seznam', 'Seznam.cz Search (Czechia)', 'regional_locale', 'regional_web', ['cs-CZ', 'cs'], 'https://search.seznam.cz/', 'https://search.seznam.cz/?q={q}', False, True, True,
     'Independent Czech search engine operating its own crawler and ranking index with strong Czech and Central European local web, map, and directory coverage.'),
    ('base-search', 'BASE (Bielefeld Academic Search Engine, Germany)', 'regional_locale', 'regional_academic', ['de-DE', 'global', 'en-US', 'fr-FR', 'es-ES'], 'https://www.base-search.net/', 'https://www.base-search.net/Search/Results?lookfor={q}', True, True, True,
     'One of the largest academic search engines globally (400M+ documents across 11,000+ OAI-PMH content providers), operated by Bielefeld University Library with an open API.'),
    ('hal-france', 'HAL Open Science Archive (France)', 'regional_locale', 'regional_academic', ['fr-FR', 'fr', 'en-US'], 'https://hal.science/', 'https://hal.science/search/index?q={q}', True, True, True,
     'French national open-access multidisciplinary research archive (CNRS/Inria) exposing a fast public Solr JSON API across French and English scientific papers and preprints.'),
    ('gallica-bnf', 'Gallica (Bibliotheque nationale de France)', 'regional_locale', 'regional_archive', ['fr-FR', 'fr'], 'https://gallica.bnf.fr/', 'https://gallica.bnf.fr/services/engine/search/sru?operation=searchRetrieve&version=1.2&query=gallica+all+%22{q}%22', True, True, True,
     'Digital library of the National Library of France providing public SRU API access to millions of historical French books, newspapers, maps, and legal records.'),
    ('eur-lex', 'EUR-Lex (Official European Union Law in 24 Languages)', 'regional_locale', 'regional_legal', ['eu', 'en-US', 'de-DE', 'fr-FR', 'es-ES', 'pt-BR', 'cs-CZ'], 'https://eur-lex.europa.eu/', 'https://eur-lex.europa.eu/search.html?scope=EURLEX&text={q}&type=quick', True, True, True,
     'Official EU law search engine indexing treaties, regulations (AI Act, GDPR, DSA), directives, and ECJ case law across all 24 official EU languages with SPARQL/REST APIs.'),
    ('europeana', 'Europeana Cultural Heritage Search', 'regional_locale', 'regional_archive', ['eu', 'en-US', 'de-DE', 'fr-FR', 'es-ES'], 'https://www.europeana.eu/', 'https://www.europeana.eu/en/search?query={q}', True, True, True,
     'Pan-European cultural heritage search engine and Search API indexing 50M+ digitized artworks, books, recordings, and historical artifacts from European institutions.'),
    ('cordis-eu', 'CORDIS (EU Research & Horizon Projects Search)', 'regional_locale', 'regional_gov', ['eu', 'en-US', 'de-DE', 'fr-FR', 'es-ES'], 'https://cordis.europa.eu/', 'https://cordis.europa.eu/search?q={q}', True, True, True,
     'Official European Commission search portal indexing Horizon Europe and Horizon 2020 funded research grants, deliverables, datasets, and consortium results.'),
    ('openaire', 'OpenAIRE Explore (European Open Science Graph)', 'regional_locale', 'regional_academic', ['eu', 'global', 'en-US', 'de-DE', 'fr-FR'], 'https://explore.openaire.eu/', 'https://explore.openaire.eu/search/find?keyword={q}', True, True, True,
     'European open science knowledge graph and REST API linking publications, research datasets, software repositories, and grant funding metadata.'),
    ('yandex-search', 'Yandex Search & Yandex Search API', 'regional_locale', 'regional_web', ['ru-RU', 'ru', 'tr-TR'], 'https://yandex.com/', 'https://yandex.com/search/?text={q}', True, True, True,
     'Independent web crawler and search engine with comprehensive Russian, Cyrillic, Eastern European, and Turkish language indexing plus an official cloud Search API.'),
    ('cyberleninka', 'CyberLeninka (Open Russian Scientific Library)', 'regional_locale', 'regional_academic', ['ru-RU', 'ru'], 'https://cyberleninka.ru/', 'https://cyberleninka.ru/search?q={q}', False, True, True,
     'Open-access Russian scientific electronic library indexing millions of Creative Commons peer-reviewed Russian articles across STEM, economics, and law.'),
    ('yaani-turkey', 'Yaani Search (Turkey)', 'regional_locale', 'regional_web', ['tr-TR', 'tr'], 'https://www.yaani.com.tr/', 'https://www.yaani.com.tr/#q={q}', False, False, True,
     'Turkish local web, news, and directory search engine tailored for Turkish-language queries and regional sources.'),
    ('scielo', 'SciELO (Scientific Electronic Library Online - LatAm & Iberia)', 'regional_locale', 'regional_academic', ['pt-BR', 'es-419', 'es-ES', 'en-US'], 'https://search.scielo.org/', 'https://search.scielo.org/?q={q}&lang={lang}', True, True, True,
     'Leading open-access scientific search engine covering peer-reviewed journals from Brazil, Mexico, Colombia, Chile, Argentina, Spain, Portugal, and South Africa.'),
    ('redalyc', 'Redalyc (Latin America & Caribbean Open Access Network)', 'regional_locale', 'regional_academic', ['es-419', 'pt-BR', 'es-ES'], 'https://www.redalyc.org/', 'https://www.redalyc.org/busquedaArticuloFiltros.oa?q={q}', False, True, True,
     'Open-access scientific indexing system covering 1,500+ diamond open-access journals across Latin America, Spain, and Portugal.'),
    ('dialnet', 'Dialnet (Hispanic Academic & Legal Search Portal)', 'regional_locale', 'regional_academic', ['es-ES', 'es-419'], 'https://dialnet.unirioja.es/', 'https://dialnet.unirioja.es/buscar/documentos?querysDismax.DOCUMENTAL_TODO={q}', False, True, True,
     'Major Spanish-language bibliographic search portal indexing Hispanic journal articles, legal analyses, books, and doctoral theses.'),
    ('coccoc-vietnam', 'Coc Coc Search (Vietnam)', 'regional_locale', 'regional_web', ['vi-VN', 'vi'], 'https://coccoc.com/search', 'https://coccoc.com/search?query={q}', False, True, True,
     'Vietnamese local web search engine built with native Vietnamese tokenization, diacritic handling, and local Vietnamese business/government indexing.'),
    ('garuda-indonesia', 'Garuda (Garba Rujukan Digital - Indonesia)', 'regional_locale', 'regional_academic', ['id-ID', 'id', 'en-US'], 'https://garuda.kemdikbud.go.id/', 'https://garuda.kemdikbud.go.id/documents?q={q}', False, True, True,
     'Official Indonesian Ministry of Education academic search engine indexing millions of Indonesian scientific journal articles, proceedings, and university publications.'),
    ('neliti-indonesia', 'Neliti (Indonesian Research Repository)', 'regional_locale', 'regional_academic', ['id-ID', 'id', 'en-US'], 'https://www.neliti.com/', 'https://www.neliti.com/search?q={q}', False, True, True,
     'Indonesian research and policy repository aggregating Indonesian university journals, policy briefs, and public economic datasets.'),
    ('lawphil-ph', 'LawPhil Project (Philippine Laws & Jurisprudence Database)', 'regional_locale', 'regional_legal', ['tl-PH', 'en-US'], 'https://lawphil.net/', 'https://lawphil.net/', False, True, True,
     'Primary open Philippine legal search repository indexing Republic Acts, Presidential Decrees, Supreme Court jurisprudence, and labor/migrant-worker statutes.'),
    ('official-gazette-ph', 'Official Gazette of the Republic of the Philippines', 'regional_locale', 'regional_gov', ['tl-PH', 'en-US'], 'https://www.officialgazette.gov.ph/', 'https://www.officialgazette.gov.ph/?s={q}', False, True, True,
     'Official journal of the Republic of the Philippines publishing signed laws, executive orders, DMW/DOLE issuances, and public proclamations.'),
    ('shodhganga-india', 'Shodhganga (INFLIBNET Indian Theses Repository)', 'regional_locale', 'regional_academic', ['hi-IN', 'en-US'], 'https://shodhganga.inflibnet.ac.in/', 'https://shodhganga.inflibnet.ac.in/simple-search?query={q}', False, True, True,
     'Open-access digital repository of 500,000+ doctoral theses submitted to Indian universities across engineering, agriculture, economics, and public policy.'),
    ('ajol-africa', 'AJOL (African Journals Online)', 'regional_locale', 'regional_academic', ['en-ZA', 'fr-AF', 'global'], 'https://www.ajol.info/', 'https://www.ajol.info/index.php/ajol/search/search?query={q}', False, True, True,
     'Largest online collection of peer-reviewed African-published scholarly journals spanning health, agriculture, engineering, and social sciences across Africa.'),

    # === QUADRANT 3: Primary Academic, Patent, Legal, Government & Open-Data Search Engines (42) ===
    ('openalex', 'OpenAlex (250M+ Global Works Open API)', 'primary_academic_gov', 'academic_graph', ['global', 'en-US', 'es-ES', 'ja-JP', 'de-DE', 'fr-FR', 'zh-CN', 'pt-BR'], 'https://openalex.org/', 'https://api.openalex.org/works?search={q}&filter=language:{lang}', True, True, True,
     'Completely free CC0 open catalog of 250M+ global scholarly works, authors, institutions, concepts, and citation graphs with native language filtering via REST API.'),
    ('semantic-scholar', 'Semantic Scholar API', 'primary_academic_gov', 'academic_graph', ['global', 'en-US'], 'https://www.semanticscholar.org/', 'https://www.semanticscholar.org/search?q={q}', True, True, True,
     'AI2 scholarly search engine and REST API providing citation contexts, TLDRs, open-access PDF links, and influential-citation counts across 200M+ papers.'),
    ('arxiv', 'arXiv Preprint Search & Atom API', 'primary_academic_gov', 'preprints', ['global', 'en-US'], 'https://arxiv.org/', 'https://export.arxiv.org/api/query?search_query=all:{q}', True, True, True,
     'Open-access preprint repository for computer science, AI, physics, mathematics, quantitative finance, and statistics with unauthenticated Atom query API.'),
    ('biorxiv-medrxiv', 'bioRxiv and medRxiv Preprint API', 'primary_academic_gov', 'preprints', ['global', 'en-US'], 'https://www.biorxiv.org/', 'https://www.biorxiv.org/search/{q}', True, True, True,
     'Primary life-sciences and clinical health preprint servers offering public JSON metadata APIs and full-text XML downloads.'),
    ('crossref', 'Crossref Metadata REST API', 'primary_academic_gov', 'academic_graph', ['global', 'en-US'], 'https://search.crossref.org/', 'https://api.crossref.org/works?query={q}', True, True, True,
     'Official DOI registration agency exposing a free unauthenticated JSON API covering 150M+ scholarly journal articles, conference proceedings, datasets, and funding links.'),
    ('core-ac-uk', 'CORE (Global Open-Access Full-Text Search)', 'primary_academic_gov', 'academic_fulltext', ['global', 'en-US', 'de-DE', 'fr-FR', 'es-ES'], 'https://core.ac.uk/', 'https://core.ac.uk/search?q={q}', True, True, True,
     'World largest aggregator of full-text open-access research papers harvested from thousands of institutional repositories worldwide, with a public REST API.'),
    ('pubmed-pmc', 'PubMed & PubMed Central (NLM E-utilities API)', 'primary_academic_gov', 'biomedical', ['global', 'en-US'], 'https://pubmed.ncbi.nlm.nih.gov/', 'https://pubmed.ncbi.nlm.nih.gov/?term={q}', True, True, True,
     'U.S. National Library of Medicine search engine and E-utilities JSON/XML API indexing 37M+ biomedical and life-sciences citations and open-access full texts.'),
    ('europe-pmc', 'Europe PMC (Open Life-Sciences Full-Text API)', 'primary_academic_gov', 'biomedical', ['eu', 'global', 'en-US'], 'https://europepmc.org/', 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&format=json', True, True, True,
     'EMBL-EBI open biomedical search platform providing unauthenticated REST JSON queries across PubMed, preprints, patents, and text-mined biological entities.'),
    ('dblp', 'DBLP Computer Science Bibliography', 'primary_academic_gov', 'academic_cs', ['global', 'en-US', 'de-DE'], 'https://dblp.org/', 'https://dblp.org/search/publ/api?q={q}&format=json', True, True, True,
     'Authoritative computer science publication index (Schloss Dagstuhl) offering free JSON/XML search APIs across conferences, journals, and workshops.'),
    ('lens-org', 'Lens.org (Global Patents & Scholarly Literature)', 'primary_academic_gov', 'patents', ['global', 'en-US'], 'https://www.lens.org/', 'https://www.lens.org/lens/search/patent/list?q={q}', True, True, True,
     'Open global search engine linking 150M+ patent records (USPTO, EPO, WIPO, JPO, CNIPA) directly to citing scholarly papers and biological sequences.'),
    ('google-patents', 'Google Patents Public Search', 'primary_academic_gov', 'patents', ['global', 'en-US', 'ja-JP', 'zh-CN', 'de-DE', 'ko-KR'], 'https://patents.google.com/', 'https://patents.google.com/?q={q}', False, True, True,
     'Global patent search engine indexing 100+ patent offices with machine-translated English/native full text, CPC classification filters, and citation graphs.'),
    ('espacenet', 'Espacenet (European Patent Office)', 'regional_locale', 'patents', ['eu', 'de-DE', 'fr-FR', 'en-US'], 'https://worldwide.espacenet.com/', 'https://worldwide.espacenet.com/patent/search?q={q}', True, True, True,
     'Official European Patent Office search engine and Open Patent Services (OPS) API indexing 140M+ worldwide patent documents with CPC classifications.'),
    ('patentscope', 'WIPO PATENTSCOPE (International PCT Patents)', 'primary_academic_gov', 'patents', ['global', 'en-US', 'fr-FR', 'es-ES', 'zh-CN', 'ja-JP', 'ar'], 'https://patentscope.wipo.int/', 'https://patentscope.wipo.int/search/en/search.jsf', False, True, True,
     'World Intellectual Property Organization multilingual patent search engine offering Cross-Lingual Information Retrieval (CLIR) across international PCT filings.'),
    ('zenodo', 'Zenodo (CERN Open Research Data & Software)', 'primary_academic_gov', 'open_data', ['global', 'eu', 'en-US'], 'https://zenodo.org/', 'https://zenodo.org/api/records?q={q}', True, True, True,
     'CERN-hosted open repository for scientific datasets, code snapshots, benchmarks, and technical reports with DOI minting and unauthenticated REST search API.'),
    ('nasa-ntrs', 'NASA Technical Reports Server (NTRS)', 'primary_academic_gov', 'gov_science', ['en-US', 'global'], 'https://ntrs.nasa.gov/', 'https://ntrs.nasa.gov/api/citations/search?q={q}', True, True, True,
     'Public NASA aerospace, robotics, software engineering, and earth-science technical report database exposing a public JSON search API.'),
    ('osti-doe', 'DOE OSTI.gov (U.S. Dept. of Energy Science Search)', 'primary_academic_gov', 'gov_science', ['en-US', 'global'], 'https://www.osti.gov/', 'https://www.osti.gov/api/v1/records?q={q}', True, True, True,
     'U.S. Department of Energy scientific and technical information search engine and public JSON API covering energy, HPC, physics, and national lab software.'),
    ('ietf-datatracker', 'IETF Datatracker & RFC Search', 'primary_academic_gov', 'standards', ['global', 'en-US'], 'https://datatracker.ietf.org/', 'https://datatracker.ietf.org/doc/search?name={q}', True, True, True,
     'Official Internet Engineering Task Force search engine and JSON API for all internet RFC specifications, working group drafts, and protocol standards.'),
    ('w3c-specs', 'W3C Technical Reports & Web Standards Search', 'primary_academic_gov', 'standards', ['global', 'en-US'], 'https://www.w3.org/TR/', 'https://www.w3.org/TR/', True, True, True,
     'Official World Wide Web Consortium catalog and JSON API for HTML, CSS, WCAG accessibility, WebGPU, ARIA, and semantic web standards.'),
    ('nist-pubs', 'NIST Publications & Cybersecurity Standards Search', 'primary_academic_gov', 'standards', ['en-US', 'global'], 'https://csrc.nist.gov/publications', 'https://csrc.nist.gov/publications/search?keywords-lg={q}', True, True, True,
     'Official National Institute of Standards and Technology catalog of AI Risk Management Frameworks, FIPS cryptography, and SP 800 cybersecurity publications.'),
    ('courtlistener', 'CourtListener (Free Law Project U.S. Case Law API)', 'primary_academic_gov', 'legal', ['en-US'], 'https://www.courtlistener.com/', 'https://www.courtlistener.com/api/rest/v4/search/?q={q}', True, True, True,
     'Non-profit open legal search engine and REST API indexing millions of U.S. federal and state court opinions, PACER dockets, and oral arguments.'),
    ('canlii', 'CanLII (Canadian Legal Information Institute)', 'regional_locale', 'legal', ['en-US', 'fr-FR'], 'https://www.canlii.org/', 'https://www.canlii.org/en/#search/text={q}', True, True, True,
     'Free bilingual (English and French) Canadian legal search engine and API indexing federal/provincial statutes, regulations, and court decisions.'),
    ('bailii', 'BAILII (British and Irish Legal Information Institute)', 'regional_locale', 'legal', ['en-GB', 'en-US'], 'https://www.bailii.org/', 'https://www.bailii.org/cgi-bin/lucy_search_1.cgi?query={q}', False, True, True,
     'Free open-access search engine for UK and Irish legislation, Supreme Court judgments, and employment/commercial tribunal decisions.'),
    ('austlii', 'AustLII (Australasian Legal Information Institute)', 'regional_locale', 'legal', ['en-AU', 'en-US'], 'https://www.austlii.edu.au/', 'https://www.austlii.edu.au/cgi-bin/sinosrch.cgi?query={q}', False, True, True,
     'Free public legal research engine covering Australian and New Zealand statutes, court judgments, and industrial relations decisions.'),
    ('federal-register', 'U.S. Federal Register API', 'primary_academic_gov', 'gov_legal', ['en-US'], 'https://www.federalregister.gov/', 'https://www.federalregister.gov/api/v1/documents.json?conditions[term]={q}', True, True, True,
     'Daily official U.S. federal rulemaking, agency notices, and executive orders searchable in real time via an unauthenticated JSON REST API.'),
    ('regulations-gov', 'Regulations.gov Public Rulemaking & Dockets API', 'primary_academic_gov', 'gov_legal', ['en-US'], 'https://www.regulations.gov/', 'https://www.regulations.gov/search?filter={q}', True, True, True,
     'Official U.S. federal regulatory docket and public-comment search engine with an open government REST API.'),
    ('sec-edgar', 'SEC EDGAR Full-Text Corporate Filings Search', 'primary_academic_gov', 'finance_gov', ['en-US', 'global'], 'https://www.sec.gov/edgar/search/', 'https://efts.sec.gov/LATEST/search-index?q={q}', True, True, True,
     'Official U.S. Securities and Exchange Commission full-text search engine and JSON API across 10-K, 10-Q, 8-K, S-1, and XBRL financial filings.'),
    ('opencorporates', 'OpenCorporates Global Company Registry Search', 'primary_academic_gov', 'corporate_registry', ['global', 'en-US', 'eu'], 'https://opencorporates.com/', 'https://opencorporates.com/companies?q={q}', True, True, True,
     'Open global corporate registry database indexing 200M+ companies across 140+ national and state jurisdictions with an API.'),
    ('usaspending', 'USAspending.gov Federal Contracts & Grants API', 'primary_academic_gov', 'gov_procurement', ['en-US'], 'https://www.usaspending.gov/', 'https://www.usaspending.gov/search', True, True, True,
     'Official U.S. Treasury open-data engine and REST API tracking federal contracts, grants, sub-awards, and agency spending.'),
    ('data-gov', 'Data.gov (U.S. Federal Open Data Catalog API)', 'primary_academic_gov', 'open_data', ['en-US'], 'https://catalog.data.gov/', 'https://catalog.data.gov/api/3/action/package_search?q={q}', True, True, True,
     'Official U.S. government CKAN open-data catalog indexing 300,000+ federal, state, and local public datasets with unauthenticated CKAN JSON search API.'),
    ('data-europa', 'data.europa.eu (Official European Open Data Portal)', 'primary_academic_gov', 'open_data', ['eu', 'en-US', 'de-DE', 'fr-FR', 'es-ES'], 'https://data.europa.eu/', 'https://data.europa.eu/data/datasets?query={q}', True, True, True,
     'Official portal harvesting 1.7M+ open public datasets from 36 European countries and EU institutions in 24 languages with SPARQL and REST search APIs.'),
    ('socrata-odn', 'Socrata Open Data Network & Catalog API', 'primary_academic_gov', 'open_data', ['en-US', 'global'], 'https://www.opendatanetwork.com/', 'https://api.us.socrata.com/api/catalog/v1?q={q}&only=datasets', True, True, True,
     'Cross-municipal discovery API indexing thousands of U.S. and global city/state 311, crime, permit, transit, and budget open datasets.'),
    ('world-bank-data', 'World Bank Open Data & Indicators API', 'primary_academic_gov', 'macro_data', ['global', 'en-US', 'es-ES', 'fr-FR', 'ar', 'zh-CN'], 'https://data.worldbank.org/', 'https://data.worldbank.org/indicator', True, True, True,
     'Global socioeconomic, GDP, labor, migration, and infrastructure indicator database with free unauthenticated JSON/XML APIs across 200+ economies.'),
    ('fred-stlouisfed', 'FRED (Federal Reserve Economic Data)', 'primary_academic_gov', 'macro_data', ['en-US', 'global'], 'https://fred.stlouisfed.org/', 'https://fred.stlouisfed.org/searchresults/?st={q}', True, True, True,
     'St. Louis Fed time-series search engine indexing 800,000+ U.S. and international macroeconomic, inflation, wage, commodity, and interest-rate series.'),
    ('oecd-data', 'OECD Data Explorer (SDMX Open API)', 'primary_academic_gov', 'macro_data', ['global', 'eu', 'en-US', 'fr-FR'], 'https://data-explorer.oecd.org/', 'https://data-explorer.oecd.org/', True, True, True,
     'International economic, labor, education, tax, and R&D statistics across OECD economies searchable via open SDMX REST APIs.'),
    ('dados-gov-br', 'Dados.gov.br (Brazil Official Open Data Portal)', 'regional_locale', 'open_data', ['pt-BR', 'pt'], 'https://dados.gov.br/', 'https://dados.gov.br/dados/conjuntos-dados', True, True, True,
     'Official Brazilian federal open-data portal indexing thousands of Portuguese-language public health, labor, finance, and geospatial datasets via CKAN API.'),
    ('datos-gob-mx', 'Datos.gob.mx (Mexico Official Open Data Portal)', 'regional_locale', 'open_data', ['es-419', 'es'], 'https://datos.gob.mx/', 'https://datos.gob.mx/busca/dataset?q={q}', True, True, True,
     'Official Mexican government open-data catalog indexing Spanish-language public procurement, census, mobility, and regulatory datasets.'),
    ('data-gov-in', 'Open Government Data Platform India (data.gov.in)', 'regional_locale', 'open_data', ['hi-IN', 'en-US'], 'https://www.data.gov.in/', 'https://www.data.gov.in/search?title={q}', True, True, True,
     'Official Indian government open-data catalog and API platform covering Indian agriculture, demographics, trade, energy, and state statistics.'),
    ('openafrica', 'openAFRICA (Africa Civic Open Data Catalog)', 'regional_locale', 'open_data', ['en-ZA', 'fr-AF', 'global'], 'https://open.africa/', 'https://open.africa/dataset?q={q}', True, True, True,
     'Largest independent civic open-data platform on the African continent indexing thousands of public government, election, health, and census datasets via CKAN API.'),
    ('saudi-open-data', 'Saudi National Open Data Portal', 'regional_locale', 'open_data', ['ar', 'en-US'], 'https://open.data.gov.sa/', 'https://open.data.gov.sa/en/datasets', True, True, True,
     'Bilingual Arabic and English Saudi Arabian government open-data portal indexing official labor, economic, and municipal datasets with open API access.'),
    ('harvard-dataverse', 'Harvard Dataverse Open Research Repository', 'primary_academic_gov', 'open_data', ['global', 'en-US'], 'https://dataverse.harvard.edu/', 'https://dataverse.harvard.edu/api/search?q={q}', True, True, True,
     'Multidisciplinary open research data repository exposing an unauthenticated JSON search API across 180,000+ replication datasets.'),
    ('kaggle-datasets-se', 'Kaggle Public Datasets & Competitions Search', 'primary_academic_gov', 'open_data', ['global', 'en-US'], 'https://www.kaggle.com/datasets', 'https://www.kaggle.com/search?q={q}', True, True, True,
     'Searchable global repository of licensed tabular, vision, audio, and NLP datasets plus reproducible competition notebooks via official Kaggle CLI/API.'),
    ('hf-hub-search', 'Hugging Face Hub Models & Datasets Search API', 'primary_academic_gov', 'ai_registry', ['global', 'en-US'], 'https://huggingface.co/models', 'https://huggingface.co/api/models?search={q}', True, True, True,
     'Unauthenticated JSON API searching 1M+ open-weight AI models, GGUF quantizations, datasets, and interactive Spaces with license and download metadata.'),

    # === QUADRANT 4: Code, Packages, Security, Web Archives, Geo, Media & Community Search (36) ===
    ('common-crawl-cdx', 'Common Crawl Index API (CDX Raw Web Archive)', 'archive_code_community', 'web_archive', ['global', 'en-US', 'ja-JP', 'de-DE', 'fr-FR', 'es-ES', 'zh-CN', 'pt-BR'], 'https://commoncrawl.org/', 'https://index.commoncrawl.org/', True, True, True,
     'Petabyte-scale open raw web crawl archive with a free CDX JSON index API supporting URL wildcard, country-TLD (*.go.jp, *.de), MIME, and ISO language filtering.'),
    ('wayback-cdx', 'Internet Archive Wayback Machine CDX API', 'archive_code_community', 'web_archive', ['global', 'en-US'], 'https://web.archive.org/', 'https://web.archive.org/cdx/search/cdx?url={q}&output=json', True, True, True,
     'Historical web snapshot search engine and free CDX JSON API allowing agents to inspect past pricing pages, dead documentation links, and historical changelogs.'),
    ('gdelt-doc', 'GDELT Project DOC 2.0 Global Multilingual News API', 'archive_code_community', 'multilingual_news', ['global', 'en-US', 'es-ES', 'fr-FR', 'de-DE', 'ar', 'zh-CN', 'ja-JP', 'ru-RU', 'pt-BR'], 'https://www.gdeltproject.org/', 'https://api.gdeltproject.org/api/v2/doc/doc?query={q}&mode=ArtList&format=json', True, True, True,
     'Real-time global news and event search engine monitoring broadcast, print, and web journalism across 100+ languages with unauthenticated sourcelang JSON queries.'),
    ('wikidata-sparql', 'Wikidata SPARQL Multilingual Knowledge Graph', 'archive_code_community', 'knowledge_graph', ['global', 'en-US', 'es-ES', 'ja-JP', 'de-DE', 'fr-FR', 'zh-CN', 'ar', 'tl-PH'], 'https://query.wikidata.org/', 'https://www.wikidata.org/w/api.php?action=wbsearchentities&search={q}&language={lang}&format=json', True, True, True,
     'Structured CC0 multilingual knowledge graph linking entities, identifiers, standards, and labels across 300+ languages via free SPARQL and Action APIs.'),
    ('osm-nominatim', 'OpenStreetMap Nominatim & Overpass Geo Search', 'archive_code_community', 'geospatial', ['global', 'en-US', 'de-DE', 'ja-JP', 'es-ES', 'fr-FR'], 'https://nominatim.openstreetmap.org/', 'https://nominatim.openstreetmap.org/search?q={q}&format=json', True, True, True,
     'Open global geocoding and structured POI search engines (Nominatim + Overpass QL) querying real-world infrastructure, transit, and facilities worldwide.'),
    ('sourcegraph', 'Sourcegraph Universal Code Search', 'archive_code_community', 'code_search', ['global', 'en-US'], 'https://sourcegraph.com/search', 'https://sourcegraph.com/search?q={q}', True, True, True,
     'Structural, regex, and symbol-aware code search engine indexing millions of public open-source repositories across GitHub and GitLab.'),
    ('grep-app', 'grep.app Instant Regex Search Across Public GitHub', 'archive_code_community', 'code_search', ['global', 'en-US'], 'https://grep.app/', 'https://grep.app/search?q={q}', False, True, True,
     'Sub-second literal and regex search engine scanning half a million public GitHub repositories for exact API usage patterns, schemas, and code idioms.'),
    ('github-code-search', 'GitHub Code & Repository Search', 'archive_code_community', 'code_search', ['global', 'en-US'], 'https://github.com/search', 'https://github.com/search?q={q}&type=code', True, True, True,
     'Symbol-aware code, issue, PR, and repository search engine supporting language:, path:, org:, and regex qualifiers across public GitHub.'),
    ('searchcode', 'Searchcode Multi-Host Open-Source Code Search', 'archive_code_community', 'code_search', ['global', 'en-US'], 'https://searchcode.com/', 'https://searchcode.com/api/codesearch_I/?q={q}', True, True, True,
     'Open code search engine and JSON API indexing repositories across GitHub, GitLab, Bitbucket, and legacy open-source forges.'),
    ('deps-dev', 'Deps.dev (Google Open Source Insights Graph API)', 'archive_code_community', 'package_registry', ['global', 'en-US'], 'https://deps.dev/', 'https://api.deps.dev/v3/systems/pypi/packages/{q}', True, True, True,
     'Free public API mapping transitive dependency graphs, SPDX licenses, OpenSSF Scorecards, and OSV advisories across PyPI, npm, Cargo, Go, Maven, and NuGet.'),
    ('libraries-io', 'Libraries.io Cross-Ecosystem Package Search', 'archive_code_community', 'package_registry', ['global', 'en-US'], 'https://libraries.io/', 'https://libraries.io/search?q={q}', True, True, True,
     'Cross-ecosystem open-source package discovery engine indexing 32+ package managers with dependent counts, licenses, and release histories.'),
    ('pypi-search', 'PyPI Python Package Index & JSON API', 'archive_code_community', 'package_registry', ['global', 'en-US'], 'https://pypi.org/', 'https://pypi.org/search/?q={q}', True, True, True,
     'Official Python package repository exposing unauthenticated per-package JSON metadata, wheel hashes, Python version bounds, and release timestamps.'),
    ('npm-registry', 'npm Registry Search API', 'archive_code_community', 'package_registry', ['global', 'en-US'], 'https://www.npmjs.com/', 'https://registry.npmjs.org/-/v1/search?text={q}', True, True, True,
     'Official JavaScript/TypeScript package registry with unauthenticated JSON search API returning quality, popularity, maintenance scores, and versions.'),
    ('crates-io-se', 'Crates.io Rust Registry Search API', 'archive_code_community', 'package_registry', ['global', 'en-US'], 'https://crates.io/', 'https://crates.io/api/v1/crates?q={q}', True, True, True,
     'Official Rust package registry exposing a public JSON search API with download counts, MSRV, licenses, and reverse dependency metadata.'),
    ('pkg-go-dev', 'pkg.go.dev Go Module Discovery', 'archive_code_community', 'package_registry', ['global', 'en-US'], 'https://pkg.go.dev/', 'https://pkg.go.dev/search?q={q}', False, True, True,
     'Official Go module and symbol search engine with auto-generated API documentation, license checks, and importer counts.'),
    ('homebrew-api', 'Homebrew Formulae & Casks JSON API', 'archive_code_community', 'package_registry', ['global', 'en-US'], 'https://formulae.brew.sh/', 'https://formulae.brew.sh/api/formula.json', True, True, True,
     'Public JSON index of 8,800+ curated open-source developer CLI tools and desktop utilities with stable versions, licenses, and install analytics.'),
    ('osv-dev', 'OSV.dev Open-Source Vulnerability Search API', 'archive_code_community', 'security_search', ['global', 'en-US'], 'https://osv.dev/', 'https://osv.dev/list?q={q}', True, True, True,
     'Open-source distributed vulnerability database and free REST API covering PyPI, npm, Cargo, Go, Linux distros, and GitHub Security Advisories.'),
    ('nvd-nist', 'NVD (National Vulnerability Database) CVE Search API', 'archive_code_community', 'security_search', ['en-US', 'global'], 'https://nvd.nist.gov/vuln/search', 'https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch={q}', True, True, True,
     'Official U.S. NIST CVE vulnerability repository providing CVSS scores, CWE weaknesses, CPE matches, and patch links via REST JSON API.'),
    ('cisa-kev-se', 'CISA KEV (Known Exploited Vulnerabilities) Live Feed', 'archive_code_community', 'security_search', ['en-US', 'global'], 'https://www.cisa.gov/known-exploited-vulnerabilities-catalog', 'https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json', True, True, True,
     'Official federal JSON feed of actively targeted software vulnerabilities prioritized for immediate defensive patching.'),
    ('shodan', 'Shodan Internet Infrastructure & Banner Search', 'archive_code_community', 'security_search', ['global', 'en-US'], 'https://www.shodan.io/', 'https://www.shodan.io/search?query={q}', True, True, True,
     'Search engine for internet-facing servers, TLS certificates, open ports, and protocol banners used for authorized defensive exposure audits.'),
    ('censys', 'Censys Internet Host & Certificate Search', 'archive_code_community', 'security_search', ['global', 'en-US'], 'https://search.censys.io/', 'https://search.censys.io/search?resource=hosts&q={q}', True, True, True,
     'Internet-wide host, TLS certificate transparency, and autonomous system search platform with an API for authorized attack-surface verification.'),
    ('crt-sh', 'crt.sh Certificate Transparency Log Search', 'archive_code_community', 'security_search', ['global', 'en-US'], 'https://crt.sh/', 'https://crt.sh/?q={q}&output=json', True, True, True,
     'Free public Certificate Transparency search engine with unauthenticated JSON output for inspecting public TLS certificates and authorized subdomains.'),
    ('openverse', 'Openverse (WordPress CC Image & Audio Search API)', 'archive_code_community', 'media_cc', ['global', 'en-US'], 'https://openverse.org/', 'https://api.openverse.org/v1/images/?q={q}', True, True, True,
     'Open-source search engine and REST API indexing 800M+ Creative Commons and public-domain images and audio files with explicit license filters.'),
    ('wikimedia-commons', 'Wikimedia Commons Open Media Search API', 'archive_code_community', 'media_cc', ['global', 'en-US', 'es-ES', 'fr-FR', 'de-DE', 'ja-JP'], 'https://commons.wikimedia.org/', 'https://commons.wikimedia.org/w/api.php?action=query&list=search&srsearch={q}&format=json', True, True, True,
     'Public repository of 100M+ freely licensed photographs, diagrams, maps, audio clips, and videos searchable via the MediaWiki JSON API.'),
    ('freesound', 'Freesound Creative Commons Audio & SFX Search API', 'archive_code_community', 'media_cc', ['global', 'en-US'], 'https://freesound.org/', 'https://freesound.org/search/?q={q}', True, True, True,
     'Collaborative CC0/CC-BY sound-effect, ambient audio, and instrument-sample database with a rich REST API for indie games and procedural video pipelines.'),
    ('polyhaven-api-se', 'Poly Haven CC0 3D, PBR Texture & HDRI API', 'archive_code_community', 'media_3d', ['global', 'en-US'], 'https://polyhaven.com/', 'https://api.polyhaven.com/assets', True, True, True,
     'Unauthenticated public JSON API listing 2,000+ completely free CC0 3D models, PBR texture sets, and HDRI lighting environments.'),
    ('godot-assetlib-se', 'Godot Engine Official Asset Library API', 'archive_code_community', 'media_3d', ['global', 'en-US'], 'https://godotengine.org/asset-library/asset', 'https://godotengine.org/asset-library/api/asset?filter={q}', True, True, True,
     'Unauthenticated JSON API searching MIT and CC0 Godot game plugins, shaders, tools, and starter templates.'),
    ('internet-archive-se', 'Internet Archive Advanced Search API', 'archive_code_community', 'web_archive', ['global', 'en-US'], 'https://archive.org/', 'https://archive.org/advancedsearch.php?q={q}&output=json', True, True, True,
     'Free JSON search API indexing tens of millions of public-domain books, software manuals, datasets, historical broadcasts, and audio recordings.'),
    ('hn-algolia', 'Hacker News Algolia Live Search API', 'archive_code_community', 'community_tech', ['global', 'en-US'], 'https://hn.algolia.com/', 'https://hn.algolia.com/api/v1/search?query={q}', True, True, True,
     'Unauthenticated real-time JSON API searching Show HN indie launches, engineering postmortems, benchmarks, and developer tool discussions.'),
    ('lobsters-se', 'Lobste.rs Computing Community Search & JSON Feeds', 'archive_code_community', 'community_tech', ['global', 'en-US'], 'https://lobste.rs/', 'https://lobste.rs/search?q={q}&what=stories', True, True, True,
     'Curated invite-only computing and systems-engineering link aggregator exposing public JSON/RSS feeds by tag (rust, databases, security, plt, compilers).'),
    ('devpost-api-se', 'Devpost Open Hackathons JSON API', 'archive_code_community', 'community_hackathons', ['global', 'en-US'], 'https://devpost.com/hackathons', 'https://devpost.com/api/hackathons?search={q}&status[]=open', True, True, True,
     'Unauthenticated JSON API listing active global software, AI, and hardware hackathons with prizes, themes, deadlines, and winning submission links.'),
    ('openalternative-se', 'OpenAlternative Open-Source SaaS Discovery', 'archive_code_community', 'community_indie', ['global', 'en-US'], 'https://openalternative.co/', 'https://openalternative.co/', False, True, True,
     'Curated open-source indie software directory indexing self-hostable alternatives to commercial SaaS tools with license and GitHub star metadata.'),
    ('alternativeto-se', 'AlternativeTo Software Comparison Search', 'archive_code_community', 'community_indie', ['global', 'en-US'], 'https://alternativeto.net/', 'https://alternativeto.net/browse/search/?q={q}', False, True, True,
     'Crowdsourced software discovery engine comparing open-source, free, and commercial alternatives filtered by OS, license, and feature tags.'),
    ('itch-jams-se', 'itch.io Indie Games & Game Jams Search', 'archive_code_community', 'community_indie', ['global', 'en-US'], 'https://itch.io/games', 'https://itch.io/search?q={q}', False, True, True,
     'Primary independent game distribution and game-jam discovery platform hosting playable browser WebGL games, open asset packs, and jam entries.'),
    ('clinicaltrials-api-se', 'ClinicalTrials.gov v2 Global Study Search API', 'primary_academic_gov', 'biomedical', ['global', 'en-US'], 'https://clinicaltrials.gov/', 'https://clinicaltrials.gov/api/v2/studies?query.term={q}', True, True, True,
     'Official NLM REST v2 API searching 500,000+ clinical studies worldwide by condition, intervention, status, location, and sponsor.'),
    ('openfda-api-se', 'OpenFDA Public Drug, Device & Food Safety API', 'primary_academic_gov', 'biomedical', ['en-US'], 'https://open.fda.gov/', 'https://api.fda.gov/drug/enforcement.json?search={q}', True, True, True,
     'Official U.S. FDA open JSON API searching adverse event reports, drug/device/food recall enforcements, and approved product labeling.'),
]


def clean(s: str) -> str:
    return re.sub(r'\s+', ' ', str(s or '').replace('\u2014', ', ').replace('\u2013', ', ')).strip()


def slug(s: str) -> str:
    return re.sub(r'[^a-z0-9-]+', '-', s.lower()).strip('-') or 'item'


def main() -> None:
    OUT_CATALOG.parent.mkdir(parents=True, exist_ok=True)
    OUT_REPO_GRAPH.parent.mkdir(parents=True, exist_ok=True)

    catalog_objs = []
    for row in ENGINES:
        eid, name, quad, cat, locs, url, tmpl, api, indep, free, desc = row
        catalog_objs.append({
            'id': eid,
            'name': name,
            'quadrant': quad,
            'category': cat,
            'locales': locs,
            'url': url,
            'query_url_template': tmpl,
            'has_api': api,
            'independent_index': indep,
            'free_tier': free,
            'description': clean(desc),
        })

    OUT_CATALOG.write_text(
        json.dumps(
            {
                'schema': 'agent-search-engines-directory.v1',
                'updated_at': TODAY,
                'engine_count': len(catalog_objs),
                'engines': catalog_objs,
            },
            indent=2,
            ensure_ascii=False,
        ) + '\n',
        encoding='utf-8',
    )

    # Convert catalog + multilingual guides + query_planner tool into Format-2 bits
    bits: list[dict] = []
    refused = []

    # Master overview & guide bits
    guides = [
        (
            'searchdir:overview',
            f'Agent Search Engines Directory: {len(catalog_objs)} Diverse Global, Regional & API Search Engines',
            f'Curated open-source directory of {len(catalog_objs)} counted search engines across 4 anti-echo-chamber quadrants (independent web indexes, regional non-English engines across 18 locales, primary academic/patent/legal/open-data APIs, and code/security/archive search engines) plus a zero-dependency multi-locale query planner CLI and multilingual search playbook.',
            f'{MOUNT_BASE}/README.md',
            'list', 'agent search engines directory', ['web_search', 'tools', 'development'],
            f'Directory of {len(catalog_objs)} diverse search engines across 18 locales with multi-locale CLI planner.',
        ),
        (
            'searchdir:multilingual-guide',
            'Multilingual & Multi-Locale Search Guide for AI Agents: 4-Quadrant Anti-Echo-Chamber Protocol',
            'Actionable engineering playbook explaining how AI agents escape English-only US SEO echo chambers by fanning out across 4 quadrants: independent web indexes (Mojeek, Marginalia, Brave, SearXNG), native-script regional search engines (Japan, Korea, China, EU, LatAm, Southeast Asia, India, Africa, Middle East), primary academic/patent/legal APIs (OpenAlex language filters, EUR-Lex, SciELO, J-STAGE, LawPhil), and raw archives (Common Crawl CDX, Wayback CDX, GDELT 100+ languages). Covers ccTLD site: filters, Accept-Language headers, and native-script keyword pivoting.',
            f'{MOUNT_BASE}/MULTILINGUAL_SEARCH_GUIDE.md',
            'guide', 'multilingual agent search', ['web_search', 'learning', 'development'],
            'Playbook for native-script pivoting, ccTLD operators, locale URL params, and 4-quadrant agent search.',
        ),
        (
            'searchdir:query-planner-cli',
            'Multi-Locale Query Planner CLI (query_planner.py + search_grid.json): Zero-Dep 4-Quadrant Search Router',
            'Pure-stdlib Python tool governed by a declarative NodeGrid (search_grid.json, zero hardcoded magic scalars) that compiles any topic plus target locales (en-US, ja-JP, ko-KR, zh-CN, de-DE, fr-FR, es-419, pt-BR, tl-PH, id-ID, vi-VN, hi-IN, ar, etc.) into a balanced 4-quadrant multi-engine query plan with exact query URLs, Accept-Language headers, and ccTLD site: operators.',
            f'{MOUNT_BASE}/query_planner.py',
            'code', 'multilingual agent search', ['code', 'web_search', 'tools'],
            'Zero-dependency Python query planner generating balanced 4-quadrant multilingual search plans.',
        ),
    ]
    for bid, title, text, link, kind, topic, cats, sh in guides:
        b = {
            'id': bid,
            'title': clean(title)[:136],
            'text': clean(text)[:1180],
            'link': link,
            'kind': kind,
            'topic': topic,
            'level': 95,
            'at': TODAY,
            'by': BY,
            'short': clean(sh)[:138],
            'categories': cats,
            'labels': ['search-engines', 'multilingual-search', 'diversity', kind],
            'other_names': [title.split(':')[0].strip()[:65]],
            'asked_as': [
                'how can AI agents search in different languages and locales for diverse sources',
                'list of alternative search engines beyond Google for AI agents',
            ],
            'in_languages': {
                'es': {
                    'short': 'Directorio de motores de busqueda globales y guia multilingue para agentes IA.',
                    'asked_as': ['como buscar en varios idiomas y motores de busqueda alternativos con un agente'],
                },
                'tl': {
                    'short': 'Direktoryo ng mga pandaigdigang search engine at gabay sa multilingual search para sa AI.',
                    'asked_as': ['listahan ng alternatibong search engine para sa mga AI agent'],
                },
            },
            'attributes': {'licence': 'MIT', 'free': True, 'lives': 'link', 'engine_count': len(catalog_objs)},
        }
        ok, reason = intel_gate.check(b)
        if ok:
            bits.append(b)
        else:
            refused.append((bid, reason))

    # Group engine IDs by quadrant for deterministic alternative_to edges
    by_quad: dict[str, list[str]] = {}
    for e in catalog_objs:
        by_quad.setdefault(e['quadrant'], []).append(f'searchdir:eng:{e["id"]}')

    for e in catalog_objs:
        bid = f'searchdir:eng:{e["id"]}'
        qlist = by_quad[e['quadrant']]
        idx = qlist.index(bid)
        conns = [{'to': 'searchdir:overview', 'kind': 'belongs_to', 'strength': 92, 'why': 'Cataloged in Agent Search Engines Directory.'}]
        for step in (1, 2, 3):
            if step < len(qlist):
                peer = qlist[(idx + step) % len(qlist)]
                if peer != bid:
                    conns.append({'to': peer, 'kind': 'alternative_to', 'strength': 82, 'why': f'Alternative {e["quadrant"].replace("_", " ")} search engine.'})
        locs_str = ', '.join(e['locales'][:6])
        b = {
            'id': bid,
            'title': f'Search Engine ({e["category"].replace("_", " ")}): {e["name"]}'[:136],
            'text': clean(f'{e["description"]} Quadrant: {e["quadrant"]}. Locales: {locs_str}. Public API: {"yes" if e["has_api"] else "web"}. Independent index: {"yes" if e["independent_index"] else "metasearch/partner"}. Free access/tier: {"yes" if e["free_tier"] else "paid"}.')[:1180],
            'link': e['url'],
            'kind': 'search_system',
            'topic': f'search engines {e["quadrant"].replace("_", " ")}',
            'level': 92,
            'at': TODAY,
            'by': BY,
            'short': f'{e["quadrant"].replace("_", " ").title()} search engine ({locs_str[:42]}){", API" if e["has_api"] else ""}.'[:138],
            'categories': ['web_search', 'tools', 'research_and_science'],
            'labels': ['search-engine', slug(e['quadrant'])[:24], slug(e['category'])[:24]] + ([ 'has-api'] if e['has_api'] else []),
            'other_names': [e['name']],
            'asked_as': [
                f'alternative search engine {e["name"]} for {locs_str}',
                f'how can an AI agent search {e["name"]} ({e["category"].replace("_", " ")})',
            ],
            'attributes': {
                'quadrant': e['quadrant'],
                'category': e['category'],
                'locales': locs_str,
                'has_api': e['has_api'],
                'independent_index': e['independent_index'],
                'free': e['free_tier'],
                'lives': 'link',
            },
            'connections': conns,
        }
        ok, reason = intel_gate.check(b)
        if ok:
            bits.append(b)
        else:
            refused.append((bid, reason))

    jsonl = ''.join(json.dumps(b, ensure_ascii=False) + '\n' for b in bits)
    OUT_REPO_GRAPH.write_text(jsonl, encoding='utf-8')
    OUT_LANE_PUB.write_text(jsonl, encoding='utf-8')
    print(f'Catalog engines: {len(catalog_objs)} | Bits written: {len(bits)} (refused: {len(refused)})')
    for r in refused:
        print('  REFUSED:', r)


if __name__ == '__main__':
    main()
