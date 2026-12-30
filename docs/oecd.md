# OECD

Monthly interest rates on one definition for about 44 areas, and the leading indicator. No key.

## May I use it at work?

<!-- terms -->
**Use at work: Yes.** Any use, also commercial, with credit. Parts may belong to others. Read in a stored copy of March 2024, because the present page could not be read.

- Publisher: OECD
- Credit line: "Source: OECD, accessed" and the date. `feeders.credit(name)` writes it.
- [Terms](https://www.oecd.org/en/about/terms-conditions.html), read on 2026-12-29. This is a reading, not legal advice.
<!-- end -->

## Call it

```python
import feeders

yields = feeders.get("oecd.yield-10y", start="2015-01-01")  # every country at once
swiss = feeders.get("oecd.yield-10y", ["CHE"])  # good for work
cycle = feeders.get("oecd.leading-indicator", ["USA", "DEU"])
```

## What is ready

<!-- series -->
| Call it as | What | Unit | How often | Since | Status | Code at the source |
| --- | --- | --- | --- | --- | --- | --- |
| `oecd.yield-10y` | 10-year government yield. Government bonds. Brazil is left out: its figure is not a market yield | % a year | monthly | 1953 | used | `OECD.SDD.STES,DSD_STES@DF_FINMARK,4.0/.M.IRLT.PA.....` |
| `oecd.rate-3m` | Three-month rate between banks | % a year | monthly | 1956 | used | `OECD.SDD.STES,DSD_STES@DF_FINMARK,4.0/.M.IR3TIB.PA.....` |
| `oecd.rate-overnight` | Overnight rate between banks | % a year | monthly | 1954 | used | `OECD.SDD.STES,DSD_STES@DF_FINMARK,4.0/.M.IRSTCI.PA.....` |
| `oecd.leading-indicator` | Composite leading indicator. The whole history is revised every month | 100 = trend | monthly | 1955 | used | `OECD.SDD.STES,DSD_STES@DF_CLI,4.1/AUS+BRA+CAN+CHN+DEU+ESP+FRA+GBR+IDN+IND+ITA+JPN+KOR+MEX+TUR+USA+ZAF.M.LI...AA...H` |
<!-- end -->

## What else could be called

About 1,500 datasets: national accounts, prices, labour, tax, house prices, trade, pensions.

```python
import feeders

feeders.available("oecd", "house prices")
feeders.dimensions("oecd", "OECD.SDD.STES,DSD_STES@DF_FINMARK,4.0")
feeders.get("oecd:OECD.SDD.STES,DSD_STES@DF_FINMARK,4.0/.M.IRLT.PA.....", ["CHE"])
```

A code is `AGENCY,DATASET,VERSION/KEY`. The key has one place for each dimension, and an empty place means "all". Except for the country, a code must cover one series only. The [OECD Data Explorer](https://data-explorer.oecd.org) builds such codes under "Developer API".

## Traps

- **Request limit.** The OECD blocks callers who ask too often. Call once for all countries, not once for each.
- **Brazil** is left out of `yield-10y`: its figure follows a lending rate of the development bank, not a bond.
- **Leading indicator:** the whole history is recalculated every month. A backtest on today's version knows the future.
- Monthly yields are generally averages of the month, not the last day.
- Dataset versions (`4.0`) change at times. `available` shows the present one.
