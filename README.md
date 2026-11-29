# liquidity-data

Relay for the Crypto Flow Monitor. A GitHub Action pulls Fed, Treasury and rates series from FRED every 6 hours into `data/liquidity.json`, which the monitor reads (GitHub serves raw files to browsers; FRED does not).

Series: DFF, DGS2, DGS10, T10YIE, THREEFYTP10, WALCL, WTREGEN, RRPONTSYD, ECBASSETSW, JPNASSETS, DEXUSEU, DEXJPUS, DTWEXBGS, DFII10, SOFR, IORB, NFCI, BAMLH0A0HYM2.

Run it manually from the Actions tab ("Refresh FRED liquidity data" → Run workflow).

Optional but recommended: add a free FRED API key (https://fred.stlouisfed.org/docs/api/api_key.html) as a repository secret named `FRED_API_KEY` (Settings → Secrets and variables → Actions). The official API is more reliable from GitHub's servers than the CSV download.
