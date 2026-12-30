# Bundesbank

Daily German government yields: a fitted zero-coupon curve and the yields of the current benchmark bonds. No key.

## May I use it at work?

<!-- terms -->
**Use at work: Yes.** Free, also commercially, if the source is named and the values are unchanged.

- Publisher: Deutsche Bundesbank
- Credit line: "Source: Deutsche Bundesbank, accessed" and the date. `feeders.credit(name)` writes it.
- [Terms](https://www.bundesbank.de/en/homepage/user-information/terms-of-use-regarding-the-reuse-of-escb-statistics-621188), read on 2026-12-29. This is a reading, not legal advice.
<!-- end -->

## Call it

```python
import feeders

curve = feeders.get("bundesbank.curve", start="2026-01-01")  # item = 1Y ... 30Y
bund = feeders.get("bundesbank.benchmark-10y", start="2026-01-01")
```

## What is ready

<!-- series -->
| Call it as | What | Unit | How often | Since | Status | Code at the source |
| --- | --- | --- | --- | --- | --- | --- |
| `bundesbank.curve` | German zero-coupon yields. Government bonds | % a year | daily | 1997 | used | `BBSIS/D.I.ZST.ZI.EUR.S1311.B.A604.R01XX+R02XX+R03XX+R05XX+R07XX+R10XX+R15XX+R20XX+R30XX.R.A.A._Z._Z.A` |
| `bundesbank.benchmark-2y` | German benchmark bond, 2 years | % a year | daily | 2014 | used | `BBSSY/D.REN.EUR.A610.000000WT0202.A` |
| `bundesbank.benchmark-5y` | German benchmark bond, 5 years | % a year | daily | 2006 | used | `BBSSY/D.REN.EUR.A620.000000WT0505.A` |
| `bundesbank.benchmark-10y` | German benchmark bond, 10 years | % a year | daily | 2001 | used | `BBSSY/D.REN.EUR.A630.000000WT1010.A` |
| `bundesbank.benchmark-30y` | German benchmark bond, 30 years | % a year | daily | 1993 | used | `BBSSY/D.REN.EUR.A640.000000WT3030.A` |
<!-- end -->

## What else could be called

About 95 datasets: securities, banks, money market, balance of payments, prices, real economy.

```python
import feeders

feeders.available("bundesbank", "securities")
feeders.dimensions("bundesbank", "BBSSY")
feeders.get("bundesbank:BBSSY/D.REN.EUR.A630.000000WT1010.A", start="2026-01-01")
```

A code is `DATASET/KEY`. On the [Bundesbank website](https://www.bundesbank.de/en/statistics/time-series-databases) the code is written with dots only, `BBSSY.D.REN...`: put a slash after the first part.

## Traps

- **Two kinds of yield.** The curve is fitted and zero-coupon. The benchmark is the traded yield of one bond, which jumps a little when the bond changes.
- Every row gets the area `DEU`, also if you call a raw code about another country.
