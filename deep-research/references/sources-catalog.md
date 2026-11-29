# Sources catalog — domain sources the Source plan picks from

Read this at Phase 2 (SKILL.md, "Source plan"): find the question's domains in the index, read only those sections, pick per sub-question.

Evidence comes from a deep-research run on 2026-11-28 that probed every keyless recipe live, plus one direct call per row added after it. This file holds what changes slowly (coverage, recipe, access class). Check the source's own docs before quoting a price or a limit: they change faster than this file.

## How to read a row

- **Access** — `keyless` (call it now) · `free key` (the user registers once, no money) · `free connector` (an MCP server in the Claude directory, free; the user connects it) · `paid` (subscription, account or contract; a paid connector already in your tool list counts as ready) · `spend` (charged per request: never call it without the user's go, even when the key is present). `free quota, then paid` rows are ready only inside the free quota: stop at the first quota or 402 answer and treat any further call as `spend`. A cell with two classes (`spend / paid`) takes the stricter one.
- **Call** — a keyless recipe is a URL to fetch with `WebFetch` or `curl -sg -A "deep-research (Claude Code)"` (`-g` because many recipes contain `[ ]`). Replace `{q}` with the URL-encoded query. Single-quote the whole URL in zsh (`$filter` and `>` break otherwise). Only the fixed parts of a recipe are pre-encoded: URL-encode every `{q}` and `{sparql}` yourself. Ask for small pages and few fields: several APIs return 100 KB+ for one record, and for the lists tagged *large* (OECD dataflows, ILO dataflows, OpenRouter models, caniuse, the full npm document) use `curl … | jq` or `head -c`, never `WebFetch`. A recipe marked POST, header or UA needs `curl`; most fetch tools send plain GETs only. A POST goes as `curl -sg -A "deep-research (Claude Code)" -H 'Content-Type: application/json' -d '<body>' '<url>'`. Some operators ask for a contact address (SEC in the User-Agent, Crossref `mailto=`, NCBI `email=`, Unpaywall `email=`, Wikimedia in the User-Agent). Never put the user's personal address there without their OK and never send a placeholder (Crossref answers 400 to a literal `mailto=…`); leave the optional ones out (Crossref and NCBI answer without them), and if a source refuses without one, report it as "would help, needs the user — contact address". `evals/check-recipes.py` calls the main recipe of each keyless source (not second recipes, DEMO_KEY rows or a few rarely used sources) and fails on a dead, empty, HTML or oversized answer: run it after editing a row.
- **From** — `any`: no key or MCP server needed, any agent or subagent calls it · `claude`: needs a connected MCP server or a key, read by the agent that makes the call (set `ENV_FILE="${ENV_FILE:-$HOME/.claude/.env}"` first, pointing at wherever you keep API keys as `NAME=value` lines; read only the one key into a variable, `K=$(grep -E '^(export )?NAME=' "$ENV_FILE" | tail -1 | cut -d= -f2- | tr -d "\"'")`, then `curl … -H "x-api-key: $K"` or put `"$K"` in the URL; never `source` the whole file, never `curl -v`, `env` or `set -x` while a key is loaded. A key never goes into a brief or the chat, and is replaced with `REDACTED` in any URL that notes or the report cite).
- **Detect** — `keyless` · `tool mcp__X__` (look for that prefix in your tool list) · `tool prefix` (look for any tool of that vendor; on a `spend` row a connected tool is still never "ready") · `key NAME` (`grep -qE '^(export )?NAME=["'"'"']?[^"'"'"'[:space:]#]+' "$ENV_FILE"`; never read the value; a `(spend)` key is never "ready") · `—` (never ready: the row needs something only the user can supply, such as a contract, an account or a contact address). An MCP row with no matching tool in your list goes under "would help, needs the user" only when the row says what the server adds over a keyless call and the question needs that; a convenience wrapper stays off the list. A connector marked "directory listing" was seen in the Claude directory and never initialised: what its tools do is the vendor's description.
- **Quality** — authority × independence of the record the source returns (`source-credibility.md`). An index of primary records (PubMed, EDGAR) is graded by the record; the papers or filings it points to still get graded one by one. For CORE, Unpaywall, Epistemonikos, Lens, OpenCorporates, Data Commons, USAFacts, Context7, deps.dev, MTEB, Epoch, Libraries.io, LMArena, e-disclosure, DaData and Checko, the `Ind` in the Quality cell follows the operator's own description, and no independent check of it turned up (several may deserve `Int`): treat that `Ind` as unverified and weigh their coverage claims as "X claims". Coverage figures written "claims" in a row are the vendor's own. Recipes not exercised: Google Trends via WebFetch, the BPstat series template, a Common Crawl index query, the ILO data call (its dataflow list works).

Prefer keyless recipes: any subagent can call them, nothing has to be connected, and the result is a citable URL. They have costs of their own. Raw payloads can be large, recipes break on encoding, and in a sandboxed Bash every API host needs `allowed_domains`; Eurostat, ECB and CBR fail TLS through the sandbox proxy, FRED's CSV breaks its HTTP/2 stream there, and IMF answers 403 to curl from some networks (no evidence that a different User-Agent fixes it). Their rows say "sandbox: fails". `WebFetch` returned data from Eurostat, CBR, FRED and IMF on 2026-11-28; ECB answered 503 to both routes, so for EUR rates fall back to Frankfurter (§ 6). Say in the report when a host failed both ways. Whether a connected MCP server costs more context than the recipe depends on tool search deferring its schemas; we have not measured it. A row recommends an MCP server only where it says what the server adds over the plain call.

## Domain index

| Domain | Use for | Section |
|---|---|---|
| Scholarly literature | papers, citations, preprints, evidence maps in any field | [§ 1](#1-scholarly-literature) |
| Medicine and clinical | trials, systematic reviews, drugs, health statistics | [§ 2](#2-medicine-and-clinical) |
| Law and regulation | statutes, case law, rulemaking: US, EU, UK, PT, RU | [§ 3](#3-law-and-regulation) |
| Statistics | national and international official statistics, FX, macro series | [§ 4](#4-official-and-international-statistics) |
| Patents and trademarks | prior art, patent families, legal status | [§ 5](#5-patents-and-trademarks) |
| Public companies | filings, XBRL financials, identifiers | [§ 6](#6-public-companies-and-markets) |
| Private companies and startups | registers, funding, enrichment | [§ 7](#7-private-companies-and-startups) |
| News and events | what happened, when, who reported it | [§ 8](#8-news-and-events) |
| Social and community | what practitioners and users say | [§ 9](#9-social-and-community) |
| Apps, SEO, demand | app-store data, search demand, traffic, web history | [§ 10](#10-apps-seo-and-demand) |
| Code and developer ecosystems | repos, packages, vulnerabilities, docs | [§ 11](#11-code-and-developer-ecosystems) |
| ML and AI models | model hubs, benchmarks, model prices | [§ 12](#12-ml-and-ai-models) |
| Design and UX | guidelines, patterns | [§ 13](#13-design-and-ux) |
| Reference and archives | encyclopedic facts, books, web archives | [§ 14](#14-reference-and-archives) |
| Russian-language sources | RU science, law, registers, statistics, media | [§ 15](#15-russian-language-sources) |

Not every question has a domain. Craft, concepts, practice, product strategy, opinion and "best practices" questions read best through web search: plan web only, plus exactly one scholarly index (OpenAlex) when published research bears on the question (HCI for design craft, organisational research for team practice), and write the Sources line (`Sources: web only` or `web only + OpenAlex`). § 9 joins only when a sub-question is about what practitioners report. § 13 applies only when the whole question is about one platform's own rules (what the HIG says about iOS sheets), never to one sub-question of a craft question. A question with no primary record behind it never makes a "would help, needs the user" list: missing nothing is the right answer there.

## 1. Scholarly literature

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **OpenAlex** | ~300M works, all fields: authors, institutions, citations, OA links, topics; daily | P·Ind (coverage comparable to Scopus/WoS in independent studies; metadata gaps such as missing abstracts and affiliations are documented) | keyless (small daily budget priced per call type: about 100 searches or about 1,000 filter calls; single-record lookups free) · free key raises it 10× | `https://api.openalex.org/works?search={q}&per-page=10&select=id,doi,title,publication_year,cited_by_count,primary_location` · filters: `&filter=publication_year:>2022,type:review` | any | keyless · key `OPENALEX_API_KEY` |
| OpenAlex MCP | same corpus with `group_works` / `analyze_works` tools | — | free connector (needs a free OpenAlex account) | `https://mcp.openalex.org/mcp` — adds aggregation without hand-built filters | claude | tool `mcp__openalex__` |
| **Crossref** | ~189M DOI records deposited by publishers (`works?rows=0`, 2026-11-28): references, funders, licences, retractions | P·Ind (the DOI registration record itself) | keyless (a real `mailto=` joins the polite pool; leave it out otherwise) | `https://api.crossref.org/works?query={q}&rows=10&select=DOI,title,issued,container-title,is-referenced-by-count` | any | keyless |
| **Semantic Scholar** | papers (claims ~200M): TLDRs, citation intent, influential citations | P·Ind | free key for search (keyless search answered 429 on every call on 2026-11-28) · keyless DOI lookups answered | search `https://api.semanticscholar.org/graph/v1/paper/search?query={q}&limit=10&fields=title,year,citationCount,tldr,externalIds` with header `x-api-key` · keyless lookup `https://api.semanticscholar.org/graph/v1/paper/DOI:{doi}?fields=title,year,citationCount,tldr` | claude (search) / any (DOI lookup) | key `S2_API_KEY` · keyless (DOI lookup) |
| Ai2 Asta corpus MCP | Semantic Scholar corpus with snippet search over full text | — | free, key optional | `https://asta-tools.allen.ai/mcp/v1` — adds passage-level search | claude | tool `mcp__asta__` |
| **arXiv** | preprints: physics, math, CS, q-bio, q-fin, stats, EE | P·Ind for "what was posted"; not peer-reviewed | keyless (1 request / 3 s) | `https://export.arxiv.org/api/query?search_query=all:{q}&max_results=10&sortBy=submittedDate` (Atom XML) | any | keyless |
| **Europe PMC** | all PubMed + PMC full text + 30+ preprint servers; full-text search | P·Ind (EMBL-EBI mirror of NLM data) | keyless | `https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&format=json&pageSize=25&resultType=lite` | any | keyless |
| Scite tallies | per DOI: how many citing statements support, contradict or mention it | S·Int (vendor classifier; an independent 2023 test found low accuracy, contrasting citations mostly labelled "mentioning": a "contested?" hint to follow up, never evidence) | keyless for tallies; search is paid | `https://api.scite.ai/tallies/{doi}` | any | keyless |
| DOAJ | vetted open-access journals and their articles | P·Ind (inclusion criteria are the de-facto OA quality filter) | keyless | `https://doaj.org/api/search/articles/{q}?pageSize=10` · journals: `/api/search/journals/{q}` | any | keyless |
| DataCite | DOIs for datasets and software | P·Ind | keyless | `https://api.datacite.org/dois?query={q}&page[size]=10` | any | keyless |
| OSF Preprints, HAL | preprints across 32 community servers (`/v2/providers/preprints/`, 2026-11-28: PsyArXiv, SocArXiv…); French open archive | P·Ind for "what was posted"; not peer-reviewed | keyless | `https://api.osf.io/v2/preprints/?filter%5Btitle%5D={q}&page%5Bsize%5D=10` · `https://api.archives-ouvertes.fr/search/?q={q}&rows=10&wt=json` | any | keyless |
| OSTI, ERIC | US Department of Energy research; US education research (IES) | P·Ind (federal repositories) | keyless | `https://www.osti.gov/api/v1/records?q={q}&rows=10` · `https://api.ies.ed.gov/eric/?search={q}&format=json&rows=10` | any | keyless |
| ORCID, ROR | researcher identities and their works; research-organisation identifiers | P·Ind (registries) | keyless (public API) | `https://pub.orcid.org/v3.0/expanded-search/?q={q}&rows=10` (header `Accept: application/json`) · `https://api.ror.org/v2/organizations?query={q}` | any (curl for ORCID) | keyless |
| CORE | open-access full texts from repositories | S·Ind (aggregator) | keyless (5 requests / 10 s) | `https://api.core.ac.uk/v3/search/works/?q={q}&limit=5` (trailing slash: without it the API answers an HTML redirect; heavy records) | any | keyless |
| Unpaywall | best legal OA copy of a DOI | P·Ind | needs the user: a real contact `email=` (a placeholder gets 422) | `https://api.unpaywall.org/v2/{doi}?email={address}` — until the user names an address, use Europe PMC or OpenAlex `primary_location` for OA links | any | — |
| Lacuna Research | ML/AI papers as a map of research directions | T·Int (new vendor) | free connector | `https://lacuna.tiptreesystems.com/api/mcp` | claude | tool `mcp__lacuna__` |
| Consensus | papers ranked with study-design filters (RCT, meta-analysis) | S·Int | paid (small free monthly quota, then paid) | `https://mcp.consensus.app/mcp` — adds design filters over raw indexes | claude | tool `mcp__consensus__` |
| Elicit, SciSpace, alphaXiv, Wiley Scholar Gateway | AI search / review workflows over papers | S·Int | paid or account | MCP connectors (Claude directory) | claude | tool prefix |

Cheapest strong path: OpenAlex or Crossref for discovery and counts, Europe PMC for life-science full text, arXiv for CS/physics preprints, Scite tallies as a hint of where to look for contesting papers (then read them). dblp blocks bots with a proof-of-work wall; reach CS venues through OpenAlex.

## 2. Medicine and clinical

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **PubMed (NCBI E-utilities)** | ~40M biomedical citations, MEDLINE-indexed | P·Ind (NLM index; MEDLINE selection criteria) | keyless (3 req/s) · free key 10 req/s | `https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term={q}&retmode=json&retmax=20` then `esummary.fcgi?db=pubmed&id={ids}&retmode=json`. Systematic reviews only: add `+AND+systematic[sb]` | any | keyless · key `NCBI_API_KEY` |
| PubMed MCP (Anthropic-hosted) | same, plus PMC full text and related-article lookup (tools listed, not exercised on 2026-11-28) | — | free connector | `https://pubmed.mcp.claude.com/mcp` | claude | tool `mcp__pubmed__` |
| **ClinicalTrials.gov API v2** | ~600k registered trials worldwide: status, arms, outcomes, posted results | P·Ind (statutory registry) | keyless | `https://clinicaltrials.gov/api/v2/studies?query.term={q}&fields=NCTId,BriefTitle,OverallStatus,Phase,EnrollmentInfo,HasResults&pageSize=20` | any | keyless |
| Clinical Trials MCP (Anthropic-hosted) | same, with eligibility and endpoint analysis tools (directory listing) | — | free connector | `https://hcls.mcp.claude.com/clinical_trials/mcp` | claude | tool `mcp__clinical_trials__` |
| **EU CTIS** | EU trial applications and authorisations under the CTR | P·Ind (EMA system; schema undocumented) | keyless, POST only | `POST https://euclinicaltrials.eu/ctis-public-api/search` body `{"searchCriteria":{"medicalCondition":"{q}"},"pagination":{"page":1,"size":25}}` | any | keyless |
| **bioRxiv / medRxiv** | life-science and medical preprints, preprint→published links | P·Ind for "what was posted"; not peer-reviewed | keyless | `https://api.biorxiv.org/details/medrxiv/{from}/{to}/0` (date window) or `/details/medrxiv/{doi}`. No keyword search: find topic preprints through Europe PMC (`SRC:PPR`) or OpenAlex, then resolve the DOI here | any | keyless |
| **openFDA** | adverse events (FAERS), labels, recalls, device events | P·Ind (FDA data, unvalidated reports) | keyless (1,000/day per IP) · free key | `https://api.fda.gov/drug/event.json?search=patient.drug.medicinalproduct:"{drug}"&count=patient.reaction.reactionmeddrapt.exact` | any | keyless |
| EMA JSON files | all EU-authorised medicines, procedures, shortages; twice daily | P·Ind | keyless (bulk 7 MB file) | `https://www.ema.europa.eu/en/documents/report/medicines-output-medicines_json-report_en.json` | any | keyless |
| NIH RePORTER | NIH-funded projects: grants, investigators, amounts, linked publications | P·Ind (NIH) | keyless, POST | `POST https://api.reporter.nih.gov/v2/projects/search` body `{"criteria":{"advanced_text_search":{"search_text":"{q}"}},"limit":10}` | any (curl) | keyless |
| DailyMed, RxNorm | US drug labels; normalised drug names and classes | P·Ind (NLM/FDA) | keyless | `https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json?drug_name={q}` · `https://rxnav.nlm.nih.gov/REST/rxcui.json?name={q}` | any | keyless |
| WHO GHO | WHO health indicators by country and year | P·Ind | keyless | `'https://ghoapi.azureedge.net/api/{indicator}?$filter=SpatialDim%20eq%20%27PRT%27'` | any | keyless |
| Arca FDA, Trials & PubMed | FDA records, MAUDE, trials, PubMed in one MCP | S·Unknown (new vendor, closed source) | free, no account | `https://app.arca.inc/api/public/mcp` | claude | tool `mcp__arca__` |
| Cochrane Library | the reference systematic reviews and CENTRAL | P·Ind | paid, contract only (no public API) | — reach reviews through PubMed (`systematic[sb]`, journal "Cochrane Database Syst Rev") | — | — |
| Epistemonikos | systematic reviews mapped to their primary studies | P·Ind | beta API for registered clients (apply; price not stated) | `https://api.epistemonikos.org/v1/documents/search?q={q}` with `Authorization: Token token="$K"` (header form per their docs; not exercised) | claude | key `EPISTEMONIKOS_TOKEN` |
| ChEMBL, Open Targets, DrugBank, AdisInsight | bioactivity, targets, drug pipelines (directory listings) | P·Ind (ChEMBL, Open Targets) · S·Int (DrugBank, Adis) | free connector (ChEMBL, Open Targets) · paid (DrugBank, Adis) | Claude directory | claude | tool prefix |

Systematic-review-grade plan: PubMed `systematic[sb]` + Europe PMC full text for the reviews, ClinicalTrials.gov (and CTIS for EU) for registered and unpublished trials (compare "has results" against what got published), forward citations from OpenAlex to find later trials that contest the key ones. WHO ICTRP's API is a paid agreement only.

## 3. Law and regulation

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **Federal Register** | daily US rules, proposed rules, notices, presidential documents | P·Ind (official) | keyless | `https://www.federalregister.gov/api/v1/documents.json?per_page=20&conditions[term]={q}` | any | keyless |
| **eCFR** | current and point-in-time Code of Federal Regulations | P·Ind | keyless | `https://www.ecfr.gov/api/versioner/v1/titles.json` · search `https://www.ecfr.gov/api/search/v1/results?query={q}` | any | keyless |
| GovInfo, Congress.gov, Regulations.gov | US Code, bills, Congressional Record, rulemaking dockets and comments | P·Ind | free key (api.data.gov; `DEMO_KEY` works for a few calls) | `https://api.congress.gov/v3/bill?api_key=DEMO_KEY` · `https://api.regulations.gov/v4/documents?filter[searchTerm]={q}&api_key=DEMO_KEY` | any (DEMO_KEY) / claude (own key) | keyless (`DEMO_KEY`, a few calls) · key `DATA_GOV_API_KEY` |
| **CourtListener** | US court opinions (the project counts ~9M; federal opinions since 1926 independently checked), RECAP dockets, citation graph | P·Ind (Free Law Project nonprofit, court records) | free account token (the free tier's rate limit was cut in 2026: plan few calls) | `https://www.courtlistener.com/api/rest/v4/search/?q={q}&type=o` with `Authorization: Token …` | claude | key `COURTLISTENER_TOKEN` · tool `mcp__courtlistener__` |
| **EUR-Lex / CELLAR** | EU treaties, regulations, directives, all 24 languages; CJEU judgments by CELEX number (no case-law search API found; search by Cellar SPARQL metadata is untested) | P·Ind (Publications Office of the EU) | keyless (SPARQL and Cellar REST) | SPARQL: `https://publications.europa.eu/webapi/rdf/sparql?query={sparql}&format=application%2Fsparql-results%2Bjson` (an unencoded `+` returns XML) · text by CELEX (header, follow redirects with `curl -L`): `https://publications.europa.eu/resource/celex/{CELEX}` with `Accept: application/xhtml+xml`, `Accept-Language: eng` | any | keyless |
| UK Find Case Law (National Archives) | UK judgments and tribunal decisions | P·Ind (official) | keyless for search and reading; any computational analysis of the judgments needs the separate transactional licence (free, application assessed) | `https://caselaw.nationalarchives.gov.uk/atom.xml?query={q}&per_page=10` | any | keyless |
| **legislation.gov.uk** | UK primary and secondary legislation, revised and as enacted | P·Ind | keyless | `https://www.legislation.gov.uk/all/data.feed?title={q}` · Act text `https://www.legislation.gov.uk/ukpga/{year}/{n}/data.xml` (*large*: 5.8 MB for the Data Protection Act 2018; ask for one section, `…/section/{n}/data.xml`) | any | keyless |
| Diário da República (PT) | official Portuguese gazette | P·Ind | no public API (OutSystems site; undocumented POST endpoints; a plain fetch returned an HTML shell) | web search for the act, then read secondary copies; dre.pt pages render in JavaScript (not tested beyond the shell) | any | — |
| Paxton, Midpage, Descrybe, CoCounsel, Lawstronaut | US case law and statutes with citators (Lawstronaut's directory listing claims 170+ jurisdictions) | S·Int (vendor-curated primary law) | paid | MCP connectors (Claude directory) | claude | tool prefix |

RU law is in § 15. For PT and other EU-member national law without an API, plan EUR-Lex for the EU layer and web search plus page reads on the official gazette for the national layer.

## 4. Official and international statistics

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **World Bank Indicators** | WDI and 45+ databases by country and year | P·Ind | keyless | `https://api.worldbank.org/v2/country/{ISO3}/indicator/{code}?format=json&date=2015:2025` | any | keyless |
| World Bank Data360 | the same data with semantic search over series descriptions | P·Ind | keyless | `POST https://data360api.worldbank.org/data360/searchv2` body `{"search":"{q}","top":5}` — use it to find indicator codes | any | keyless |
| **Eurostat** | EU statistics: economy, demography, trade, health, NUTS regions | P·Ind | keyless (sandbox: fails, use WebFetch) | `https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/{dataset}?format=JSON&lang=EN&geo=PT&time=2024` | any | keyless |
| **OECD SDMX** | OECD indicators: economy, tax, education, health | P·Ind | keyless | `https://sdmx.oecd.org/public/rest/data/{dataflow}/{key}?startPeriod=2020&format=jsondata` (the flow list at `/public/rest/dataflow/all` is ~9 MB XML: `curl` and grep it, or find the flow id through web search) | any | keyless |
| **IMF** | WEO, IFS, BOP | P·Ind | keyless (uncertain: 200 on an open network, 403 to curl through the sandbox; WebFetch answered on 2026-11-28) | `https://www.imf.org/external/datamapper/api/v1/{indicator}/{ISO3}` | any | keyless |
| **ECB Data Portal** | exchange rates, policy rates, HICP, monetary data | P·Ind | keyless (sandbox: fails; 2026-11-28 also 503 to WebFetch; Frankfurter carries the same EUR reference rates) | `https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?lastNObservations=10&format=jsondata` | any | keyless |
| Our World in Data | curated long-run series (health, energy, economy) with sources per chart | S·Ind (aggregator of P sources; cites each) | keyless | `https://ourworldindata.org/grapher/{chart-slug}.csv?csvType=filtered&country=~{ISO3}` (several: `~PRT~ESP`; without `csvType=filtered` the whole-world file comes back) · metadata `…/{chart-slug}.metadata.json` | any | keyless |
| UK ONS, Statistics Canada, ABS (Australia) | national official statistics | P·Ind | keyless | `https://api.beta.ons.gov.uk/v1/datasets?limit=20` · `POST https://www150.statcan.gc.ca/t1/wds/rest/getCubeMetadata` body `[{"productId":"{id}"}]` · `https://data.api.abs.gov.au/rest/dataflow/ABS/{flow}` (SDMX) | any (curl for POST) | keyless |
| UN SDG, ILO, UN Comtrade (preview) | SDG indicators, labour, customs trade (UNData's SDMX flow `DF_UNDATA_WDI` answered 500: use World Bank for WDI) | P·Ind | keyless (Comtrade full API needs a free key) | `https://unstats.un.org/SDGAPI/v1/sdg/Indicator/Data?indicator={id}` · `https://sdmx.ilo.org/rest/data/ILO,{flow}/all?format=jsondata&lastNObservations=1` (take the flow id from `https://sdmx.ilo.org/rest/dataflow/ILO`, *large*; guessed ids 404; data call not exercised) · `https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode={m49}&period=2024&cmdCode={hs}&flowCode=X` | any | keyless |
| US: BLS | labour, prices, employment series | P·Ind | keyless (v1: 25 queries/day) · free key for v2 (500/day) | `https://api.bls.gov/publicAPI/v1/timeseries/data/{series}` | any | keyless · key `BLS_API_KEY` |
| US: FRED | St. Louis Fed series (rates, macro; each series names its source agency) | P·Ind | keyless CSV (undocumented, may close; sandbox: fails) · free key for the API | `https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}` | any (CSV) / claude (API) | keyless · key `FRED_API_KEY` |
| US: Census, BEA | census and survey data; national accounts | P·Ind | free key (keyless calls answer "Missing Key"; BEA rejects `DEMO_KEY`) | `https://api.census.gov/data/…&key=…` · `https://apps.bea.gov/api/data?UserID=…` | claude | key `CENSUS_API_KEY`, `BEA_API_KEY` |
| **Portugal: BPstat** | Banco de Portugal monetary, financial and external statistics | P·Ind | keyless | `https://bpstat.bportugal.pt/data/v1/domains/{domain}/datasets/{dataset}?lang=EN&series_ids={id}` | any | keyless |
| Portugal: INE | Portuguese official statistics | P·Ind | the JSON endpoint answers 200 with an empty body (2026-11-28, twice) | `https://www.ine.pt/ine/json_indicador/pindica.jsp?op=2&varcd={code}&lang=EN` — use Eurostat or BPstat for PT series; re-test before relying on it | any | — |
| Data Commons (Google) | one graph over UN, World Bank, Census, Eurostat, CDC | S·Ind (aggregator of P sources) | free key + connector | MCP `https://api.datacommons.org/mcp` (`X-API-Key`); no REST recipe here | claude | tool `mcp__datacommons__` (a key alone is not ready) |
| USAFacts | normalised US government data (directory listing) | S·Ind (nonprofit aggregator) | free connector | `https://data.mcp.usafacts.org/mcp` | claude | tool `mcp__usafacts__` |

Cite the agency, not the aggregator: a FRED or Data Commons number is the source agency's number, and the report says whose.

## 5. Patents and trademarks

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **EPO Open Patent Services** | worldwide bibliographic data, families (INPADOC), legal status, full text | P·Ind | free key (OAuth; free quota per week) | `https://ops.epo.org/3.2/rest-services/published-data/search?q={cql}` with Bearer token | claude | key `EPO_OPS_KEY` |
| USPTO Open Data Portal | US applications, grants, assignments, file wrappers | P·Ind | free key | `https://api.uspto.gov/api/v1/patent/applications/search?q={q}` with key header | claude | key `USPTO_API_KEY` |
| Google Patents (BigQuery) | worldwide publications, full text, citations | P·Ind | paid infrastructure (GCP project; first TB/month free) | SQL on `patents-public-data.patents.publications` | claude | — |
| Lens.org, WIPO PATENTSCOPE | global patents + scholarly links; PCT data | P·Ind | paid / trial | — | claude | — |
| Patent MCPs (Solve Intelligence, Patlytics, IP Author, Clerq), GleanMark (USPTO trademarks) | prior-art search, claim charts, trademark clearance | S·Int | paid (Claude directory) | MCP connectors | claude | tool prefix |

No keyless patent API is left: USPTO paused PatentsView's search API on 2026-03-20 for its migration (return announced, no date; the host does not resolve). For a quick look without keys, try web search over patents.google.com pages and read them (not tested); for prior-art claims, recommend the EPO free key.

## 6. Public companies and markets

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **SEC EDGAR submissions** | every filing of a US registrant by CIK | P·Ind (statutory filings) | keyless (UA: SEC asks for a contact in the User-Agent; `submissions` and `companyconcept` answered a plain UA on 2026-11-28, `company_tickers.json` returned 403 to the catalog's UA and 200 to another run's call; cause unconfirmed) | `https://data.sec.gov/submissions/CIK{10-digit}.json` · CIK without the ticker file: EDGAR full-text search below returns `ciks` per hit | any (curl) | keyless |
| **SEC XBRL facts** | normalised financial facts from 10-K/10-Q/20-F | P·Ind | keyless | `https://data.sec.gov/api/xbrl/companyconcept/CIK{10-digit}/us-gaap/{concept}.json` (zero-pad the CIK to 10 digits or it 404s; revenue is often `RevenueFromContractWithCustomerExcludingAssessedTax`) · all facts `/api/xbrl/companyfacts/CIK{10-digit}.json` (*large*) | any | keyless |
| **EDGAR full-text search** | full text of filings and exhibits since 2001 | P·Ind | keyless | `https://efts.sec.gov/LATEST/search-index?q=%22{phrase}%22&forms=10-K` | any | keyless |
| filings.xbrl.org | ESEF annual reports of EU/EEA and UK listed issuers | P·Ind | keyless | `https://filings.xbrl.org/api/filings?filter[entity.name]={q}` (exact registered name only: "SAP SE" returned nothing on 2026-11-28; take the LEI from GLEIF and filter by it instead) | any | keyless |
| OpenFIGI | ticker / ISIN / CUSIP → FIGI mapping | P·Ind (Bloomberg-run open standard) | keyless (25 req/min) | `POST https://api.openfigi.com/v3/mapping` body `[{"idType":"TICKER","idValue":"{ticker}"}]` | any | keyless |
| ECB / Frankfurter / Bank of Russia | official FX reference rates | P·Ind | keyless | `https://api.frankfurter.dev/v1/latest?base=EUR` (ECB basket: no RUB) · ECB in § 4 · CBR in § 15 for RUB | any | keyless |
| Yahoo Finance chart | daily prices for global tickers | S·Unknown (unofficial, unlicensed) | keyless in practice | `https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range=5y&interval=1mo` — prices only, cite carefully | any | keyless |
| Alpha Vantage, FMP, Twelve Data | prices, fundamentals, estimates | S·Int (vendor-normalised) | free key with tight daily limits, then paid | MCP connectors in the Claude directory (Alpha Vantage, FMP) · REST with key (all three) | claude | key `ALPHAVANTAGE_API_KEY` … · tool prefix |
| Financial Datasets | statements, transcripts, filings via MCP | S·Int | spend | MCP connector | claude | tool prefix (spend) |
| S&P (Kensho kfinance, listed as "Deterministic Retrieval"), LSEG, FactSet, Morningstar, PitchBook, Moody's, Daloopa, Quartr … (Fitch and Macrobond appeared in one run's parse only) | institutional fundamentals, estimates, ratings, transcripts | P/S·Int (licensed) | paid, enterprise | Claude directory partner connectors | claude | tool prefix |

For a public company, EDGAR (or ESEF in the EU) is the primary record; vendor fundamentals are a convenience layer and get cited as such. App-download and revenue estimates for private apps are in § 10.

## 7. Private companies and startups

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **GLEIF LEI** | legal-entity reference data, parent/child links | P·Ind | keyless | `https://api.gleif.org/api/v1/lei-records?filter[entity.legalName]={q}&page[size]=5` | any | keyless |
| **Wikidata** | founders, HQ, parent org, industry, identifiers | S·Ind (crowd-curated, check references) | keyless (throttled: one query at a time, back off on 429) | SPARQL `https://query.wikidata.org/sparql?query={sparql}&format=json` | any | keyless |
| UK Companies House | the statutory UK register: officers, PSC, filings, accounts | P·Ind | free key | `https://api.company-information.service.gov.uk/search/companies?q={q}` (key as Basic-auth user) | claude | key `COMPANIES_HOUSE_API_KEY` |
| German register (Unternehmensregister, Bundesanzeiger) | German annual accounts and disclosures | P·Ind | no read API; OffeneRegister bulk dump (often down) | web search for the filing, then read the page (not tested) | any | — |
| Product Hunt | launches, votes, alternatives | S·Int (community + vendor) | free connector: the hosted MCP signs in with a Product Hunt account (a free developer token is for the GraphQL API, non-commercial); Claude directory listing unconfirmed | `https://mcp.producthunt.com/mcp` | claude | tool `mcp__producthunt__` |
| Crunchbase, PitchBook, Dealroom, CB Insights, Tracxn, Specter | funding rounds, investors, valuations | S·Int (vendor-curated) | paid (Specter's MCP reportedly gives 100 free calls a day, unverified) | MCP connectors (Claude directory for Crunchbase, PitchBook, CB Insights, Specter) | claude | tool prefix |
| Apollo, Harmonic, Crustdata | company and people enrichment | S·Int | spend / paid | MCP connectors | claude | tool prefix (spend) |
| OpenCorporates | company records across 100+ jurisdictions | P·Ind (register copies) | paid | — | claude | — |

Funding and valuation figures for private companies rarely have a primary record. Treat vendor numbers as "Crunchbase reports…", and look for the company's own press release or a register filing.

## 8. News and events

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **GDELT DOC 2.0** | global online news in 65 languages, last 3 months; timelines, tone | S·Ind (machine index of outlets) | keyless, throttled to one call per 5 s (429 on every call on 2026-11-28, also after a pause; one retry, never loop) | `https://api.gdeltproject.org/api/v2/doc/doc?query={q}&mode=artlist&maxrecords=50&format=json&timespan=3m` | any | keyless |
| **Google News RSS** | any query as headlines + outlet + link | S·Ind (index; outlets vary) | keyless (undocumented feed; terms limit it to personal, non-commercial reading) | `https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en` (RU: `hl=ru&gl=RU&ceid=RU:ru`) | any | keyless |
| Outlet RSS (TASS, Interfax, Kommersant, Meduza, Expresso …) | per-outlet headlines, no search | S·Int/Ind per outlet | keyless | the outlet's feed URL (RU feeds often need `curl -L` and redirect; some refuse non-browser clients: report it, don't spoof) | any (curl) | keyless |
| Guardian Open Platform, NYT APIs | full article text (Guardian); NYT archive search | S·Ind | free key (non-commercial) | `https://content.guardianapis.com/search?q={q}&show-fields=bodyText&api-key=…` | claude | key `GUARDIAN_API_KEY`, `NYT_API_KEY` |
| NewsAPI.ai / Event Registry | event clustering over news (claims 150k publishers and an archive since 2014) | S·Int | free tokens, then paid; official MCP | `https://mcp.newsapi.ai/mcp` | claude | tool prefix · key `NEWSAPI_AI_KEY` |
| Bing Search APIs (incl. news) | — | — | retired 2025-08-11 | — | — | — |

News search answers "who reported what, when". Go back to the primary document (filing, ruling, dataset) for any load-bearing number.

## 9. Social and community

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **Hacker News (Algolia)** | full HN stories and comments, sortable, filterable by points | T·Unknown (`⚠manipulable` UGC; strong practitioner signal for tech) | keyless | `https://hn.algolia.com/api/v1/search?query={q}&tags=story&numericFilters=points%3E50&hitsPerPage=20` | any | keyless |
| **Stack Exchange** | Stack Overflow and 170 sites: questions, answers, votes | T·Unknown (UGC with votes) | keyless (300/day, read from `quota_max`) · a free key raises the quota (10k/day reported, unverified) | `https://api.stackexchange.com/2.3/search/advanced?q={q}&site=stackoverflow&sort=votes&pagesize=10&filter=withbody` | any | keyless |
| Mastodon, Bluesky (public reads) | posts, hashtag timelines; Bluesky search needs an app password | T·Unknown | keyless reads | `https://mastodon.social/api/v1/timelines/tag/{tag}?limit=20` | any | keyless |
| Telegram public channels | last ~20 posts of a public channel | T·Unknown | keyless (web preview) | `https://t.me/s/{channel}` | any | keyless |
| Reddit API | posts and comments | T·Unknown | OAuth app with approval | — use web search with `site:reddit.com`; reading threads directly was not tested | any | — |
| xAI `x_search` | X posts searched through xAI's Responses API | T·Unknown | spend | xAI Responses API with the `x_search` tool | claude | key `XAI_API_KEY` (spend) |
| X API (official MCP) | posts, full-archive search | T·Unknown | spend (per post read; needs an X developer account) | `https://api.x.com/mcp` | claude | tool prefix (spend) |
| YouTube Data API | video and channel metadata, comments | T·Unknown | free key (daily quota) | `https://www.googleapis.com/youtube/v3/search?q={q}&part=snippet&key=…` | claude | key `YOUTUBE_API_KEY` |
| VK API, Telegram MTProto, TGStat | RU social posts and channel analytics | T·Unknown | VK: free token (quotas not published) · MTProto: a phone-number account, ban risk for automated reads · TGStat: paid API | none here: for public channels use the Telegram preview row above | claude | — |

UGC is a signal of what people say, never proof of what is true. Count it as `⚠manipulable` per the rubric.

## 10. Apps, SEO and demand

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **iTunes Search / Lookup** | any App Store app: rating, rating count, price, release notes, version | P·Ind for listing facts (Apple's own data) | keyless | `https://itunes.apple.com/search?term={q}&entity=software&country=us&limit=10` · `https://itunes.apple.com/lookup?id={appId}` | any | keyless |
| **Wayback Machine CDX** | capture history of any URL: when a page changed | P·Ind (archive record) | keyless | `https://web.archive.org/cdx/search/cdx?url={url}&output=json&limit=50&collapse=digest` | any | keyless |
| Common Crawl index | monthly crawls since 2008 | P·Ind | keyless | `https://index.commoncrawl.org/{crawl-id}-index?url={url}&output=json` | any | keyless |
| **DataForSEO** | SERPs, keyword volumes, Google Trends, App Store / Play data, backlinks | S·Int (vendor-collected) | spend (pay-as-you-go balance) | REST `https://api.dataforseo.com/v3/…` with Basic auth; official MCP | claude | key `DATAFORSEO_LOGIN` (spend) |
| Yandex Search API / Wordstat | RU web search and search demand | P·Ind for demand counts | spend (per 1,000 requests) | Yandex Search API (REST); Yandex's own MCP repository exists, its hosted remote is unconfirmed | claude | key `YANDEX_SEARCH_API_KEY` (spend) |
| Ahrefs, Semrush, Similarweb, Sensor Tower, Appfigures (public data) | backlinks, traffic estimates, app downloads and revenue estimates | S·Int (modelled estimates) | paid | official MCPs | claude | tool prefix |
| Google Trends | search interest over time | P·Ind | official API is alpha allowlist only; unofficial scrapers break (pytrends archived 2025-04) | trends.google.com renders in JavaScript (a plain read is not tested), or DataForSEO Trends (spend) | — | — |

Download and revenue numbers for apps you don't own are modelled estimates from every vendor, including the paid ones; say so in the report.

## 11. Code and developer ecosystems

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **GitHub REST** | repos, stars, releases, issues, code search | P·Ind for repo facts | keyless (60 req/h) · token 5,000 req/h | `https://api.github.com/search/repositories?q={q}&sort=stars&per_page=10` · `https://api.github.com/repos/{owner}/{repo}/releases?per_page=5` · when `gh` is logged in, `gh api …` (read-only calls) lifts the limit | any (keyless) / claude (`gh`) | keyless |
| **Context7** | current, version-specific library docs and snippets | S·Ind (crawled official docs) | free connector · REST unverified (the vendor guide says every request needs a key; one run got three keyless answers) | `mcp__context7__resolve-library-id` → `mcp__context7__query-docs` | claude | tool `mcp__context7__` |
| **npm, PyPI** | package metadata, versions, dependencies | P·Ind | keyless | `https://registry.npmjs.org/{pkg}/latest` (the bare `/{pkg}` document is *large*: 7 MB for react) · `https://pypi.org/pypi/{pkg}/json` · downloads `https://api.npmjs.org/downloads/point/last-month/{pkg}` | any | keyless |
| **deps.dev** | dependency graphs, licences, advisories, OpenSSF scorecards across ecosystems | P·Ind (Google Open Source Insights) | keyless | `https://api.deps.dev/v3/systems/{ecosystem}/packages/{pkg}/versions/{version}` (ecosystem: npm, pypi, cargo, go or maven; the package form without a version lists every version, *large*) | any | keyless |
| **OSV.dev** | known vulnerabilities by package and version | P·Ind (aggregates GHSA, NVD, PyPA, RustSec) | keyless | `POST https://api.osv.dev/v1/query` body `{"package":{"name":"{pkg}","ecosystem":"npm"},"version":"{v}"}` | any | keyless |
| IETF Datatracker | Internet-Drafts and RFCs: status, versions, working groups | P·Ind (standards body record) | keyless | `https://datatracker.ietf.org/api/v1/doc/document/?title__icontains={q}&limit=10&format=json` | any | keyless |
| Libraries.io | dependents counts and rank across package managers (claims 32+) | S·Ind | free key (the docs require `api_key` on every request, 60 req/min; a keyless GET answered on 2026-11-28, don't rely on it) | `https://libraries.io/api/{platform}/{pkg}?api_key=…` (*large*: 560 KB for react) | claude | key `LIBRARIES_IO_API_KEY` |
| MDN, caniuse | web platform reference and browser support | P·Ind | keyless | `https://developer.mozilla.org/api/v1/search?q={q}&locale=en-US` · `https://raw.githubusercontent.com/Fyrd/caniuse/main/fulldata-json/data-2.0.json` (*large*, 5 MB) | any | keyless |
| Apple developer docs (JSON) | every Apple framework symbol and article | P·Ind | keyless (undocumented JSON) | `https://developer.apple.com/tutorials/data/documentation/{framework}.json` | any | keyless |
| Stack Exchange | see § 9 | | | | | |

## 12. ML and AI models

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **Hugging Face Hub** | models, datasets, Spaces, papers: downloads, likes, licences, cards | P·Ind for hub facts; model cards are the author's claims | keyless (public repos) | `https://huggingface.co/api/models?search={q}&sort=downloads&limit=20` · card: `https://huggingface.co/{repo}/raw/main/README.md` | any | keyless |
| Hugging Face MCP | model, dataset, paper and docs search tools | — | free (Claude directory; OAuth) | `https://huggingface.co/mcp` | claude | tool `mcp__huggingface__` |
| **MTEB / ruMTEB results** | embedding benchmark scores per model and task, incl. Russian | P·Ind (benchmark maintainers; submissions self-reported) | keyless | scores per model: the `model-index` YAML block at the top of the model card (`https://huggingface.co/{repo}/raw/main/README.md`), or `WebFetch` the MTEB leaderboard Space. The `datasets/mteb/results` API returns repo metadata only, no scores | any | keyless |
| **OpenRouter models** | every served model: context length, per-token prices, parameters | P·Int (reseller's own price list) | keyless | `https://openrouter.ai/api/v1/models` (*large*, ~1 MB: filter with jq, command below the table) | any | keyless |
| LMArena leaderboard | 26 human-preference leaderboards | S·Int (crowd votes; LMArena publishes its own ratings) | keyless via HF | `https://datasets-server.huggingface.co/rows?dataset=lmarena-ai/leaderboard-dataset&config=text&split=latest&length=50` | any | keyless |
| Artificial Analysis | intelligence, speed and price indices (self-described as independent) | S·Int | free key + connector (the free API requires attribution to artificialanalysis.ai) | `https://mcp.artificialanalysis.ai/mcp`; no REST recipe here | claude | tool `mcp__artificialanalysis__` (a key alone is not ready) |
| Epoch AI | 2,000+ notable models: compute, parameters, cost | P·Ind | keyless CSV downloads | `https://epoch.ai/data/` (CSV/ZIP) | any | keyless |

OpenRouter filter: `curl -s https://openrouter.ai/api/v1/models | jq -r '.data[] | select(.id | test("{q}"; "i")) | [.id, .context_length, .pricing.prompt, .pricing.completion] | @tsv'`

Adoption and maintenance of a model's code or serving library (stars, release cadence, open issues): GitHub REST, § 11. Papers with Code is gone (redirects to HF Trending Papers). Encodechka is legacy; its author points to ruMTEB.

## 13. Design and UX

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **Apple HIG (JSON)** | the full Human Interface Guidelines tree | P·Ind for Apple platforms | keyless (undocumented JSON) | `https://developer.apple.com/tutorials/data/design/human-interface-guidelines.json` · subpages `/design/human-interface-guidelines/{topic}.json` | any | keyless |
| Mobbin | curated screens and flows from top apps | S·Int | paid (MCP on Pro+) | official MCP | claude | tool `mcp__mobbin__` |
| Nielsen Norman Group | usability research articles | S·Ind | keyless RSS (titles only) | `https://www.nngroup.com/feed/rss/` + `WebFetch` the article | any | keyless |

Material 3, Baymard, Page Flows, Dribbble and Behance have no usable open API; design questions are mostly web-only plus the HIG JSON.

## 14. Reference and archives

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **Wikipedia REST / MediaWiki** | article summaries and search in 300+ languages | T·Ind (use for orientation; cite its sources) | keyless | `https://{lang}.wikipedia.org/api/rest_v1/page/summary/{title}` · search `https://{lang}.wikipedia.org/w/api.php?action=query&list=search&srsearch={q}&format=json` | any | keyless |
| **Wikidata** | structured facts with references | S·Ind | keyless | § 7 | any | keyless |
| Open Library, Internet Archive | books, editions; digitised items and datasets | P·Ind for bibliographic facts | keyless | `https://openlibrary.org/search.json?q={q}&limit=10` · `https://archive.org/advancedsearch.php?q={q}&fl[]=identifier,title&rows=10&output=json` | any | keyless |
| Wolfram\|Alpha | computed and curated facts | S·Ind | free AppID (non-commercial) | `https://api.wolframalpha.com/v1/result?i={q}&appid=…` | claude | key `WOLFRAM_APP_ID` |
| Official MCP Registry | which MCP servers exist, their packages and remotes | T·Unknown (self-published entries) | keyless | `https://registry.modelcontextprotocol.io/v0.1/servers?search={q}&version=latest` | any | keyless |

## 15. Russian-language sources

| Source | Covers | Quality | Access | Call | From | Detect |
|---|---|---|---|---|---|---|
| **CyberLeninka** | Russian open-access scholarly articles, full text | P·Ind for the papers' text (repository) | keyless (the POST search is undocumented; OAI-PMH is the documented route) | `POST https://cyberleninka.ru/api/search` body `{"mode":"articles","q":"{q}","size":10,"from":0}` · OAI-PMH `https://cyberleninka.ru/oai?verb=ListRecords&metadataPrefix=oai_dc` | any (curl for POST) | keyless |
| **Bank of Russia** | official daily FX rates, key rate | P·Ind | keyless (sandbox: fails, use WebFetch) | `https://www.cbr.ru/scripts/XML_daily.asp?date_req={DD/MM/YYYY}` (windows-1251 XML) | any | keyless |
| RU outlet RSS, Habr RSS | news headlines; engineering articles | S per outlet | keyless | `https://habr.com/ru/rss/news/?fl=ru` · outlet feeds | any | keyless |
| Google News RSS (RU) | RU news by query | S·Ind | keyless | § 8 with `hl=ru&gl=RU&ceid=RU:ru` | any | keyless |
| Yandex Search API / Wordstat | RU web search and search demand | P·Ind (demand) | spend | Yandex Search API (REST); Yandex's own MCP repository exists, its hosted remote is unconfirmed | claude | key `YANDEX_SEARCH_API_KEY` (spend) |
| DaData, Checko | company card by INN: status, founders, financials | S·Ind (repackaged ФНС/Росстат data) | free key with a daily free quota, then paid (`free quota, then paid`: stop at the quota) | REST with key | claude | key `DADATA_API_KEY`, `CHECKO_API_KEY` |
| КонсультантПлюс, Гарант | the Russian legal reference systems | P·Int (licensed copies of law) + commentary | paid | API by contract | claude | — |
| e-disclosure.ru | official disclosures of Russian issuers | P·Ind | paid feed | — | claude | — |

**Unreachable from a non-Russian network on 2026-11-28:** pravo.gov.ru (official publication of laws), fedstat.ru / ЕМИСС, rosstat.gov.ru, egrul.nalog.ru, bo.nalog.gov.ru (ГИР БО), Rospatent, MOEX ISS, НЭБ, the lenta.ru feed, kad.arbitr.ru (captcha); eLibrary.ru is mixed (one run read a page, another timed out). The cause is unknown; two untested hypotheses are geo-blocking and the Russian Trusted Root CA. A second foreign network may fail the same way, so re-test from a Russian IP with that CA installed before calling them unreachable in general. Do not plan them as ready. Read their pages through web search caches and secondary sources, flag the gap in the report, and name the source under Sources worth connecting only when a route exists (a RU-based runner or a paid reseller is the user's call).

## Dead or retired (do not plan)

PatentsView search API (paused by USPTO since 2026-03-20, return announced without a date; host does not resolve) · Papers with Code (redirects to HF) · Bing Search APIs, the v7 family (retired 2025-08-11) · PulseMCP v0beta API (sunset 2026-09; a v0.1 API exists, access terms unverified) · Stooq CSV (bot wall) · dblp API (proof-of-work wall) · FAOSTAT keyless API (now needs a login; origin was down on 2026-11-28, so unverified) · INE Portugal JSON (200 with an empty body) · pytrends (archived 2025-04).

## Finding a source that is not here

Search the Claude connectors directory (`search_mcp_registry` tool, when present) and the official MCP Registry (§ 14). A community MCP server runs someone else's code with your rights, and registry popularity says little about safety: read the repository, prefer a vendor-hosted or official server, and give it read-only scope. Adding a row here follows the same evidence bar as this file: an official docs page plus one successful call.
