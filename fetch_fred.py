"""Pull FRED series used by the Crypto Flow Monitor into data/liquidity.json (runs on GitHub Actions; uses FRED_API_KEY secret)."""
import csv, io, json, os, time, urllib.request, datetime

SERIES = ["DFF", "DGS2", "DGS10", "T10YIE", "THREEFYTP10", "WALCL", "WTREGEN", "RRPONTSYD",
          "ECBASSETSW", "JPNASSETS", "DEXUSEU", "DEXJPUS", "DTWEXBGS", "DFII10", "SOFR", "IORB",
          "NFCI", "BAMLH0A0HYM2"]
CUTOFF = (datetime.date.today() - datetime.timedelta(days=800)).isoformat()

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36",
      "Accept": "text/csv,application/json;q=0.9,*/*;q=0.8"}
API_KEY = os.environ.get("FRED_API_KEY", "").strip()

def get(url, timeout=20):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.read().decode()

def via_api(sid):
    url = (f"https://api.stlouisfed.org/fred/series/observations?series_id={sid}&api_key={API_KEY}"
           f"&file_type=json&observation_start={CUTOFF}")
    obs = json.loads(get(url, 30))["observations"]
    return [[o["date"], float(o["value"])] for o in obs if o["value"] not in (".", "")]

def via_csv(sid):
    rows = list(csv.reader(io.StringIO(get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd={CUTOFF}"))))
    out = []
    for d, v in rows[1:]:
        try:
            out.append([d, float(v)])
        except ValueError:
            pass  # FRED uses "." for missing days
    return out

def fetch(sid):
    methods = ([("api", via_api)] if API_KEY else []) + [("csv", via_csv)]
    for name, fn in methods:
        for attempt in range(2):
            try:
                s = fn(sid)
                if s:
                    return s
            except Exception as e:
                print(sid, name, "attempt", attempt + 1, "failed:", e)
                time.sleep(3)
    return None

prev = {}
try:
    prev = json.load(open("data/liquidity.json")).get("series", {})
except Exception:
    pass

data = {"updated": datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z", "series": {}}
for sid in SERIES:
    s = fetch(sid)
    if s:
        data["series"][sid] = s
    elif sid in prev:
        data["series"][sid] = prev[sid]  # keep last good copy
    print(sid, len(s) if s else "FAILED (kept previous)" if sid in prev else "FAILED")
    time.sleep(1)

os.makedirs("data", exist_ok=True)
with open("data/liquidity.json", "w") as f:
    json.dump(data, f, separators=(",", ":"))
