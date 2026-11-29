"""Pull FRED series used by the Crypto Flow Monitor into data/liquidity.json (runs on GitHub Actions)."""
import csv, io, json, os, time, urllib.request, datetime

SERIES = ["DFF", "DGS2", "DGS10", "T10YIE", "THREEFYTP10", "WALCL", "WTREGEN", "RRPONTSYD",
          "ECBASSETSW", "JPNASSETS", "DEXUSEU", "DEXJPUS", "DTWEXBGS", "DFII10", "SOFR", "IORB",
          "NFCI", "BAMLH0A0HYM2"]
CUTOFF = (datetime.date.today() - datetime.timedelta(days=800)).isoformat()

def fetch(sid):
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}&cosd={CUTOFF}"
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "liquidity-relay"}), timeout=60) as r:
                rows = list(csv.reader(io.StringIO(r.read().decode())))
            out = []
            for d, v in rows[1:]:
                try:
                    out.append([d, float(v)])
                except ValueError:
                    pass  # FRED uses "." for missing days
            return out
        except Exception as e:
            print(sid, "attempt", attempt + 1, "failed:", e)
            time.sleep(5)
    return None

data = {"updated": datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z", "series": {}}
for sid in SERIES:
    s = fetch(sid)
    if s:
        data["series"][sid] = s
    print(sid, len(s) if s else "FAILED")
    time.sleep(1)

os.makedirs("data", exist_ok=True)
with open("data/liquidity.json", "w") as f:
    json.dump(data, f, separators=(",", ":"))
