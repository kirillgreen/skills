#!/usr/bin/env python3
"""Live check of the main keyless recipes in references/sources-catalog.md.

Covers one recipe per keyless source, not every recipe in the catalog: second
recipes on a row, DEMO_KEY rows and a few rarely used sources are not called
here. Calls each recipe once with a canned query and fails (exit 1) when a source the
catalog calls keyless answers with an error, an empty body, an HTML page where
data was expected, no records, or a payload far above its size budget. Known
flaky hosts (throttled, UA- or network-dependent) are reported but do not fail
the run. Rows marked dead in the catalog must stay dead: a dead row that starts
answering fails too, so the catalog gets updated.

Never calls a keyed, paid or spend source and never reads an env file.

Usage:
  python3 -I evals/check-recipes.py hosts   # print hosts (for a sandbox allow-list)
  python3 -I evals/check-recipes.py         # run; results JSON goes to $TMPDIR

When you change a recipe in the catalog, change it here too.
"""
import json, os, re, subprocess, sys, tempfile, urllib.parse as up
from concurrent.futures import ThreadPoolExecutor

UA = "deep-research (Claude Code)"
KB = 1024

def J(t):
    return json.loads(t)

def path(t, *ks):
    d = J(t)
    for k in ks:
        d = d[k]
    return d

def nonempty(*ks):
    def f(t):
        v = path(t, *ks)
        if v is None or v is False:
            return False, f"{'/'.join(map(str, ks))} is {v}"
        n = len(v) if hasattr(v, "__len__") else 1
        return n > 0, f"{'/'.join(map(str, ks))} n={n}"
    return f

def contains(*needles):
    def f(t):
        return all(s in t for s in needles), "contains " + ",".join(needles)
    return f

def regex(p, mn=1):
    def f(t):
        n = len(re.findall(p, t))
        return n >= mn, f"/{p}/ x{n}"
    return f

def lines(mn):
    def f(t):
        n = len([l for l in t.splitlines() if l.strip()])
        return n >= mn, f"lines={n}"
    return f

def toplist(t):
    v = J(t)
    return isinstance(v, list) and len(v) > 0, f"list n={len(v) if isinstance(v, list) else '?'}"

def wikidata(q):
    return "https://query.wikidata.org/sparql?query=" + up.quote(q) + "&format=json"

def R(name, sec, url, check, method="GET", body=None, hdr=None, budget=200, flaky=False, html_ok=False):
    """budget: max KB before the row counts as oversized (catalog says: ask for small pages)."""
    return dict(name=name, sec=sec, url=url, check=check, method=method, body=body,
                hdr=hdr or [], budget=budget, flaky=flaky, html_ok=html_ok)

JH = ["Accept: application/json"]
CT = ["Content-Type: application/json"]
SPARQL = up.quote("SELECT ?w WHERE { ?w a <http://publications.europa.eu/ontology/cdm#work> } LIMIT 3")

ROWS = [
    # § 1 Scholarly
    R("OpenAlex", "1", "https://api.openalex.org/works?search=creatine&per-page=10&select=id,doi,title,publication_year,cited_by_count,primary_location", nonempty("results")),
    R("Crossref", "1", "https://api.crossref.org/works?query=creatine&rows=10&select=DOI,title,issued,container-title,is-referenced-by-count", nonempty("message", "items")),
    R("Semantic Scholar DOI lookup", "1", "https://api.semanticscholar.org/graph/v1/paper/DOI:10.1038/nature12373?fields=title,year,citationCount,tldr", contains('"title"'), flaky=True),
    R("arXiv", "1", "https://export.arxiv.org/api/query?search_query=all:embedding&max_results=10&sortBy=submittedDate", regex(r"<entry>")),
    R("Europe PMC", "1", "https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=creatine&format=json&pageSize=25&resultType=lite", nonempty("resultList", "result")),
    R("Scite tallies", "1", "https://api.scite.ai/tallies/10.1038/nature12373", contains("total")),
    R("DOAJ articles", "1", "https://doaj.org/api/search/articles/creatine?pageSize=10", nonempty("results")),
    R("DataCite", "1", "https://api.datacite.org/dois?query=creatine&page[size]=10", nonempty("data"), budget=400),
    R("OSF Preprints", "1", "https://api.osf.io/v2/preprints/?filter%5Btitle%5D=creatine&page%5Bsize%5D=10", nonempty("data")),
    R("HAL", "1", "https://api.archives-ouvertes.fr/search/?q=creatine&rows=10&wt=json", nonempty("response", "docs")),
    R("OSTI", "1", "https://www.osti.gov/api/v1/records?q=battery&rows=10", toplist),
    R("ERIC", "1", "https://api.ies.ed.gov/eric/?search=literacy&format=json&rows=10", nonempty("response", "docs")),
    R("ORCID", "1", "https://pub.orcid.org/v3.0/expanded-search/?q=creatine&rows=10", nonempty("expanded-result"), hdr=JH),
    R("ROR", "1", "https://api.ror.org/v2/organizations?query=oxford", nonempty("items")),
    R("CORE", "1", "https://api.core.ac.uk/v3/search/works/?q=creatine&limit=5", nonempty("results"), budget=2000, flaky=True),
    # § 2 Medicine
    R("PubMed esearch", "2", "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&term=creatine+AND+systematic[sb]&retmode=json&retmax=20", nonempty("esearchresult", "idlist")),
    R("ClinicalTrials.gov", "2", "https://clinicaltrials.gov/api/v2/studies?query.term=creatine&fields=NCTId,BriefTitle,OverallStatus,Phase,EnrollmentInfo,HasResults&pageSize=20", nonempty("studies")),
    R("EU CTIS (POST)", "2", "https://euclinicaltrials.eu/ctis-public-api/search", contains("ctNumber"), method="POST", body='{"searchCriteria":{"medicalCondition":"diabetes"},"pagination":{"page":1,"size":25}}', hdr=CT),
    R("medRxiv window", "2", "https://api.biorxiv.org/details/medrxiv/2026-11-01/2026-11-07/0", nonempty("collection"), budget=600),
    R("openFDA", "2", 'https://api.fda.gov/drug/event.json?search=patient.drug.medicinalproduct:%22aspirin%22&count=patient.reaction.reactionmeddrapt.exact', nonempty("results")),
    R("NIH RePORTER (POST)", "2", "https://api.reporter.nih.gov/v2/projects/search", nonempty("results"), method="POST", body='{"criteria":{"advanced_text_search":{"search_text":"creatine"}},"limit":10}', hdr=CT, budget=400),
    R("DailyMed", "2", "https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json?drug_name=aspirin", nonempty("data")),
    R("RxNorm", "2", "https://rxnav.nlm.nih.gov/REST/rxcui.json?name=aspirin", lambda t: (bool(path(t, "idGroup").get("rxnormId")), "rxnormId")),
    R("WHO GHO", "2", "https://ghoapi.azureedge.net/api/WHOSIS_000001?$filter=SpatialDim%20eq%20%27PRT%27", nonempty("value")),
    # § 3 Law
    R("Federal Register", "3", "https://www.federalregister.gov/api/v1/documents.json?per_page=20&conditions[term]=privacy", nonempty("results")),
    R("eCFR search", "3", "https://www.ecfr.gov/api/search/v1/results?query=privacy", nonempty("results")),
    R("EUR-Lex SPARQL (JSON)", "3", "https://publications.europa.eu/webapi/rdf/sparql?query=" + SPARQL + "&format=application%2Fsparql-results%2Bjson", nonempty("results", "bindings")),
    R("UK Find Case Law", "3", "https://caselaw.nationalarchives.gov.uk/atom.xml?query=negligence&per_page=10", regex(r"<entry")),
    R("legislation.gov.uk Act", "3", "https://www.legislation.gov.uk/ukpga/2018/12/data.xml", regex(r"(?i)data protection"), budget=20000),
    # § 4 Statistics
    R("World Bank", "4", "https://api.worldbank.org/v2/country/PRT/indicator/NY.GDP.MKTP.CD?format=json&date=2015:2025", lambda t: (len(J(t)) > 1 and len(J(t)[1]) > 0, "records")),
    R("Eurostat", "4", "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/demo_pjan?format=JSON&lang=EN&geo=PT&time=2024&sex=T&age=TOTAL", contains('"value"'), flaky=True),
    R("OECD data", "4", "https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES@DF_CLI/all?startPeriod=2025&lastNObservations=1&format=jsondata", contains('"dataSets"'), budget=2000),
    R("IMF", "4", "https://www.imf.org/external/datamapper/api/v1/NGDP_RPCH/PRT", lambda t: (bool(path(t, "values")), "values"), flaky=True),
    R("ECB", "4", "https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?lastNObservations=10&format=jsondata", contains('"dataSets"'), flaky=True),
    R("Our World in Data (filtered)", "4", "https://ourworldindata.org/grapher/life-expectancy.csv?csvType=filtered&country=~PRT", lines(3), budget=50),
    R("ONS", "4", "https://api.beta.ons.gov.uk/v1/datasets?limit=20", nonempty("items")),
    R("Statistics Canada (POST)", "4", "https://www150.statcan.gc.ca/t1/wds/rest/getCubeMetadata", contains("SUCCESS"), method="POST", body='[{"productId":"18100004"}]', hdr=CT, budget=400),
    R("ABS", "4", "https://data.api.abs.gov.au/rest/dataflow/ABS/CPI", regex(r"(?i)dataflow")),
    R("UN SDG", "4", "https://unstats.un.org/SDGAPI/v1/sdg/Indicator/Data?indicator=1.1.1", contains("data"), budget=2000),
    R("UN Comtrade preview", "4", "https://comtradeapi.un.org/public/v1/preview/C/A/HS?reporterCode=620&period=2023&cmdCode=0901&flowCode=X", nonempty("data")),
    R("BLS", "4", "https://api.bls.gov/publicAPI/v1/timeseries/data/LNS14000000", lambda t: (path(t, "status") == "REQUEST_SUCCEEDED", "status")),
    R("FRED CSV", "4", "https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10", lines(5), budget=600, flaky=True),
    R("BPstat domains", "4", "https://bpstat.bportugal.pt/data/v1/domains?lang=EN", lambda t: (len(t) > 200, "bytes")),
    # § 6 Public companies
    R("SEC submissions", "6", "https://data.sec.gov/submissions/CIK0000320193.json", nonempty("filings", "recent", "accessionNumber"), budget=2000),
    R("SEC XBRL concept", "6", "https://data.sec.gov/api/xbrl/companyconcept/CIK0000320193/us-gaap/RevenueFromContractWithCustomerExcludingAssessedTax.json", nonempty("units")),
    R("EDGAR full-text search", "6", "https://efts.sec.gov/LATEST/search-index?q=%22going%20concern%22&forms=10-K", nonempty("hits", "hits")),
    R("OpenFIGI (POST)", "6", "https://api.openfigi.com/v3/mapping", lambda t: (bool(J(t)[0].get("data")), "data"), method="POST", body='[{"idType":"TICKER","idValue":"AAPL"}]', hdr=CT),
    R("Frankfurter", "6", "https://api.frankfurter.dev/v1/latest?base=EUR", nonempty("rates")),
    R("Yahoo chart", "6", "https://query1.finance.yahoo.com/v8/finance/chart/AAPL?range=5y&interval=1mo", nonempty("chart", "result"), flaky=True),
    # § 7 Private companies
    R("GLEIF", "7", "https://api.gleif.org/api/v1/lei-records?filter[entity.legalName]=Apple&page[size]=5", nonempty("data")),
    R("Wikidata", "7", wikidata("SELECT ?i WHERE { ?i wdt:P31 wd:Q5 } LIMIT 3"), nonempty("results", "bindings"), flaky=True),
    # § 8 News
    R("GDELT DOC", "8", "https://api.gdeltproject.org/api/v2/doc/doc?query=creatine&mode=artlist&maxrecords=50&format=json&timespan=3m", nonempty("articles"), flaky=True),
    R("Google News RSS", "8", "https://news.google.com/rss/search?q=creatine&hl=en-US&gl=US&ceid=US:en", regex(r"<item>")),
    # § 9 Social
    R("Hacker News", "9", "https://hn.algolia.com/api/v1/search?query=duolingo&tags=story&numericFilters=points%3E50&hitsPerPage=20", nonempty("hits")),
    R("Stack Exchange", "9", "https://api.stackexchange.com/2.3/search/advanced?q=swiftui&site=stackoverflow&sort=votes&pagesize=10&filter=withbody", nonempty("items")),
    R("Mastodon tag", "9", "https://mastodon.social/api/v1/timelines/tag/swift?limit=20", toplist),
    R("Telegram preview", "9", "https://t.me/s/telegram", regex(r"tgme_widget_message_text"), html_ok=True),
    # § 10 Apps
    R("iTunes search", "10", "https://itunes.apple.com/search?term=duolingo&entity=software&country=us&limit=10", nonempty("results")),
    R("Wayback CDX", "10", "https://web.archive.org/cdx/search/cdx?url=example.com&output=json&limit=50&collapse=digest", lambda t: (len(J(t)) > 1, "rows")),
    # § 11 Code
    R("GitHub search", "11", "https://api.github.com/search/repositories?q=swiftui&sort=stars&per_page=10", nonempty("items"), flaky=True),
    R("npm latest", "11", "https://registry.npmjs.org/react/latest", contains('"version"')),
    R("PyPI", "11", "https://pypi.org/pypi/requests/json", nonempty("info"), budget=400),
    R("deps.dev version", "11", "https://api.deps.dev/v3/systems/npm/packages/react/versions/18.3.1", contains("versionKey")),
    R("OSV (POST)", "11", "https://api.osv.dev/v1/query", nonempty("vulns"), method="POST", body='{"package":{"name":"lodash","ecosystem":"npm"},"version":"4.17.15"}', hdr=CT),
    R("IETF Datatracker", "11", "https://datatracker.ietf.org/api/v1/doc/document/?title__icontains=http&limit=10&format=json", nonempty("objects")),
    R("MDN search", "11", "https://developer.mozilla.org/api/v1/search?q=fetch&locale=en-US", nonempty("documents")),
    R("Apple docs JSON", "11", "https://developer.apple.com/tutorials/data/documentation/swiftui.json", contains("identifier"), budget=2000),
    # § 12 ML
    R("Hugging Face models", "12", "https://huggingface.co/api/models?search=embedding&sort=downloads&limit=20", toplist),
    R("HF model card (MTEB model-index)", "12", "https://huggingface.co/intfloat/multilingual-e5-large/raw/main/README.md", contains("model-index", "MTEB"), budget=2000, html_ok=True),
    R("LMArena via HF", "12", "https://datasets-server.huggingface.co/rows?dataset=lmarena-ai/leaderboard-dataset&config=text&split=latest&length=50", nonempty("rows")),
    # § 13 Design
    R("Apple HIG JSON", "13", "https://developer.apple.com/tutorials/data/design/human-interface-guidelines/sheets.json", contains("identifier")),
    R("NN/g RSS", "13", "https://www.nngroup.com/feed/rss/", regex(r"<item>"), budget=400),
    # § 14 Reference
    R("Wikipedia summary", "14", "https://en.wikipedia.org/api/rest_v1/page/summary/Creatine", contains("extract")),
    R("Open Library", "14", "https://openlibrary.org/search.json?q=dune&limit=10", nonempty("docs"), budget=600),
    R("Internet Archive", "14", "https://archive.org/advancedsearch.php?q=dune&fl[]=identifier,title&rows=10&output=json", nonempty("response", "docs")),
    R("MCP Registry", "14", "https://registry.modelcontextprotocol.io/v0.1/servers?search=github&version=latest", nonempty("servers")),
    # § 15 Russian
    R("CyberLeninka (POST)", "15", "https://cyberleninka.ru/api/search", contains("articles"), method="POST", body='{"mode":"articles","q":"креатин","size":10,"from":0}', hdr=CT),
    R("Bank of Russia", "15", "https://www.cbr.ru/scripts/XML_daily.asp", regex(r"<Valute", 5), flaky=True),
    R("Habr RSS", "15", "https://habr.com/ru/rss/news/?fl=ru", regex(r"<item>")),
]

# Dead rows must stay dead; if one answers with data, update the catalog.
DEAD = [
    R("PatentsView search", "dead", "https://search.patentsview.org/api/v1/patent/?q=%7B%22_text_any%22:%7B%22patent_title%22:%22battery%22%7D%7D", nonempty("patents")),
    R("Papers with Code", "dead", "https://paperswithcode.com/api/v1/papers/?q=bert", nonempty("results")),
    R("PulseMCP", "dead", "https://api.pulsemcp.com/v0beta/servers?query=github", nonempty("servers")),
    R("dblp", "dead", "https://dblp.org/search/publ/api?q=bert&format=json", nonempty("result", "hits")),
    R("INE Portugal JSON", "dead", "https://www.ine.pt/ine/json_indicador/pindica.jsp?op=2&varcd=0008074&lang=EN", lambda t: (len(t.strip()) > 50, "bytes")),
]

def call(r):
    try:
        return _call(r)
    except Exception as e:  # one broken row must not kill the run
        return dict(name=r["name"], sec=r["sec"], status="000", kb=0, ok=False,
                    flaky=r["flaky"], note=f"crash: {type(e).__name__}", host=up.urlparse(r["url"]).hostname)

def _call(r):
    cmd = ["curl", "-q", "-sg", "-A", UA, "--max-time", "25", "-L", "-o", "-",
           "-w", "\n__CODE__%{http_code}", "-X", r["method"]]
    for h in r["hdr"]:
        cmd += ["-H", h]
    if r["body"] is not None:
        cmd += ["--data-raw", r["body"]]
    cmd.append(r["url"])
    p = subprocess.run(cmd, capture_output=True, timeout=40)
    out = p.stdout.decode("utf-8", "replace")
    m = re.search(r"\n__CODE__(\d+)$", out)
    body = out[:m.start()] if m else out
    code = m.group(1) if m else "000"
    size = len(body.encode())
    ok, note = False, ""
    if p.returncode != 0:  # e.g. 28 = --max-time hit: the body may be truncated
        note = f"curl exit {p.returncode} (HTTP {code})"
    elif not code.startswith("2"):
        note = f"HTTP {code}"
    elif size == 0:
        note = "empty body"
    elif not r["html_ok"] and re.match(r"\s*<(!doctype html|html)", body, re.I):
        note = "HTML instead of data"
    else:
        try:
            ok, note = r["check"](body)
            if not ok:
                note = "no records: " + note
        except Exception as e:
            note = f"unparseable: {type(e).__name__}"
    if ok and size > r["budget"] * KB:
        ok, note = False, f"oversized: {size // KB} KB > {r['budget']} KB"
    return dict(name=r["name"], sec=r["sec"], status=code, kb=size // KB, ok=ok,
                flaky=r["flaky"], note=note, host=up.urlparse(r["url"]).hostname)

def main():
    if len(sys.argv) > 1 and sys.argv[1] == "hosts":
        print(",".join(sorted({up.urlparse(r["url"]).hostname for r in ROWS + DEAD})))
        return 0
    with ThreadPoolExecutor(6) as ex:
        live = list(ex.map(call, ROWS))
        dead = list(ex.map(call, DEAD))
    failed = [x for x in live if not x["ok"] and not x["flaky"]]
    flaky = [x for x in live if not x["ok"] and x["flaky"]]
    revived = [x for x in dead if x["ok"]]
    for x in live:
        mark = "ok  " if x["ok"] else ("warn" if x["flaky"] else "FAIL")
        print(f"{mark} §{x['sec']:>2} {x['name']:<34} {x['status']} {x['kb']:>5} KB  {x['note']}")
    for x in dead:
        print(f"{'REVIVED' if x['ok'] else 'dead   '} {x['name']:<34} {x['status']}  {x['note']}")
    out = os.path.join(os.environ.get("TMPDIR", tempfile.gettempdir()), "deep-research-check-recipes.json")
    with open(out, "w") as f:
        json.dump({"live": live, "dead": dead}, f, indent=1, ensure_ascii=False)
    print(f"\n{len(live) - len(failed) - len(flaky)}/{len(live)} ok · {len(flaky)} flaky warn · {len(failed)} FAIL · {len(revived)} dead rows revived · {out}")
    return 1 if failed or revived else 0

if __name__ == "__main__":
    sys.exit(main())
