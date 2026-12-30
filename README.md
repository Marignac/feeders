# feeders

Free official macro and market data in Python, one module for each source. No keys, no accounts, and nothing to install except Python 3.10 or newer.

```python
import feeders

rows = feeders.get("bis.reer", ["CHE", "USA"], start="2020-01-01")
rows[-1]
# Row(series='bis.reer', area='USA', item='', date=..., value=..., unit='2020 = 100', source='bis', ...)

feeders.save(rows, "reer.csv")  # opens in Excel
feeders.frame(rows)  # a pandas table, if pandas is installed
feeders.credit("bis.reer")  # the line to print under the chart
```

> **Before you use it at work:** the IMF needs permission first (copyright@imf.org). The Swiss National Bank (SNB) and Yahoo modules are not for use at work. [Details, and what to use instead](docs/TERMS.md).

## Put it into a project

1. On this page press the green **Code** button, then **Download ZIP**, and unpack it.
2. Copy the inner folder **`feeders`** (the one with `catalogue.csv` in it) next to your own script.
3. `import feeders` works. That is all.

With git you can also run `python -m pip install git+https://github.com/Marignac/feeders`.

**On a company computer:** the proxy set in Windows is used by itself. If IT blocks a site, ask them to allow the hosts listed at the top of [`feeders/web.py`](feeders/web.py). If you need pandas in a virtual environment, keep that environment on the local disk (`C:\...`), not in SharePoint or OneDrive.

## Use it with an AI coding tool

The instructions are in [`feeders/AGENTS.md`](feeders/AGENTS.md), inside the folder you copy. Tools do not always look there by themselves, so add this line to the `AGENTS.md` or `CLAUDE.md` at the top of your own project, or paste it into the chat:

```text
For macro and market data, use the feeders library. Read feeders/AGENTS.md first, or https://github.com/Marignac/feeders/blob/main/feeders/AGENTS.md. This project is for: [work / personal].
```

## The sources

"Use at work" is our reading of the terms, not legal advice. **IMF needs permission first, SNB and Yahoo are not for work.** [Details, and what to use instead](docs/TERMS.md).

<!-- overview -->
| Source | Guide | Ready series | Use at work | In short |
| --- | --- | --- | --- | --- |
| Bank for International Settlements | [bis](docs/bis.md) | 20 | Yes | Allowed with the BIS named. No extra charge to your users for the statistics. |
| Bank of England | [boe](docs/boe.md) | 4 | Yes | Database: Open Government Licence, some exchange rates excluded. The yield curve files refer to the general terms, which are narrower, so ask before you redistribute those. |
| Deutsche Bundesbank | [bundesbank](docs/bundesbank.md) | 5 | Yes | Free, also commercially, if the source is named and the values are unchanged. |
| U.S. Commodity Futures Trading Commission | [cftc](docs/cftc.md) | 3 | Yes | Public domain. The CFTC asks to be named. |
| European Central Bank | [ecb](docs/ecb.md) | 6 | Yes | Free, also commercially, if the source is named and the values are unchanged. |
| International Monetary Fund | [imf](docs/imf.md) | 33 | Only with permission, ask first | Reuse with credit is allowed, but commercial reuse needs a yes from copyright@imf.org first. Bulk download by a program needs permission too. |
| Ministry of Finance, Japan | [mof](docs/mof.md) | 1 | Yes | Public Data License 1.0: commercial use is allowed with the source named. |
| OECD | [oecd](docs/oecd.md) | 4 | Yes | Any use, also commercial, with credit. Parts may belong to others. Read in a stored copy of March 2024, because the present page could not be read. |
| Reserve Bank of Australia | [rba](docs/rba.md) | 1 | Yes | Financial data may be used commercially, without implying endorsement. Tell customers that the data is free at the RBA if you charge for access. |
| Swiss National Bank | [snb](docs/snb.md) | 1 | **No** | Allowed for non-commercial purposes only. At work, use oecd.yield-10y for Switzerland. |
| Tesouro Nacional, Brazil | [tesouro](docs/tesouro.md) | 1 | Yes | Open Database License: name the source, and share a database made from it alike. |
| U.S. Department of the Treasury | [treasury](docs/treasury.md) | 3 | Yes | A work of the US government, so free of copyright in the US. No page with terms for these files was found. |
| The World Bank | [worldbank](docs/worldbank.md) | 41 | Yes | CC BY 4.0 unless an indicator says otherwise in its description. |
| Yahoo Finance | [yahoo](docs/yahoo.md) | 1 | **No** | The terms forbid automated collection and any commercial purpose without written permission (sections 2(d), 2(e) and 2(h)). |
<!-- end -->

Also: [press releases of central banks](docs/news.md). Each guide shows how to call the source, every ready series with its code, what else the source has, and its traps.

## Find what you need

| You want | In Python | In a terminal |
| --- | --- | --- |
| a ready series | `feeders.search("inflation")` | `python -m feeders search inflation` |
| its values | `feeders.get("bis.cpi", ["CHE"])` | `python -m feeders get bis.cpi CHE --save cpi.csv` |
| what else a source has | `feeders.available("oecd", "house prices")` | `python -m feeders available oecd house prices` |
| the choices in a dataset | `feeders.dimensions("bis", "WS_EER")` | `python -m feeders dimensions bis WS_EER` |
| something not ready | `feeders.get("source:code")` | `python -m feeders get "source:code"` |
| does everything still work | | `python -m feeders check` |

In the guides, **used** means that one of our own tools uses the series already. **Ready, not used yet** means it was called and checked, but nothing depends on it so far.

To add a series for good, add a line to [`feeders/catalogue.csv`](feeders/catalogue.csv) and run `python scripts/update_docs.py`.

## Read the rows correctly

- `area` is a three-letter country code, `EMU` for the euro area. For the CFTC it is a futures market, for Yahoo a symbol. You may ask with two letters (`CH`) as well.
- `date` is the **last day of the period**, not the day of publication. December inflation has 31 December, but nobody knew it before January.
- `published` is filled only where the source says it exactly, which is the CFTC since September 2022.
- **Values are as revised today.** GDP, trade and leading indicators are changed for years. A backtest on them knows the future.
- Yields are not all of the same kind: US, Japan, the euro area and `boe.par-yields` are par yields. Germany's curve, `boe.curve` and Switzerland are zero-coupon yields. The OECD gives monthly averages.
- Nothing is filled in or interpolated. An answer without values is an error, and a country without values is a warning.

## Good to know

- Downloads are kept in memory for ten minutes within one program. Nothing is written to disk unless you call `save`.
- Data does not belong in this repository, only code.
- FRED is left out because its terms forbid storage.
- The check of all ready series except Yahoo passed on 2026-12-29. Sources change their files without notice, so run `python -m feeders check` when something looks wrong.
- The list of Yahoo symbols began with FinanceDatabase, under the MIT licence: [notice](THIRD_PARTY_NOTICES.md).
