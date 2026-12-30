# Bank of England

UK zero-coupon curve, par yields, Bank Rate and SONIA, daily. No key.

## May I use it at work?

<!-- terms -->
**Use at work: Yes.** Database: Open Government Licence, some exchange rates excluded. The yield curve files refer to the general terms, which are narrower, so ask before you redistribute those.

- Publisher: Bank of England
- Credit line: "Source: Bank of England, accessed" and the date. `feeders.credit(name)` writes it.
- [Terms](https://www.bankofengland.co.uk/legal), read on 2026-12-29. This is a reading, not legal advice.
<!-- end -->

## Call it

```python
import feeders

par = feeders.get("boe.par-yields", start="2020-01-01")  # item = 5Y, 10Y, 20Y
rate = feeders.get("boe.bank-rate", start="2020-01-01")
curve = feeders.get("boe.curve")  # this month, 1Y ... 40Y
```

## What is ready

<!-- series -->
| Call it as | What | Unit | How often | Since | Status | Code at the source |
| --- | --- | --- | --- | --- | --- | --- |
| `boe.curve` | UK zero-coupon yields, 1 to 40 years. Government bonds. Current month only. The archive is a separate file, see the guide | % a year | daily | 2026 | used | `latest-yield-curve-data.zip` |
| `boe.par-yields` | UK par yields, 5, 10 and 20 years. Government bonds | % a year | daily | 1993 | used | `IUDSNPY=5Y,IUDMNPY=10Y,IUDLNPY=20Y` |
| `boe.bank-rate` | Bank Rate. Policy rate of the central bank | % a year | daily | 1975 | ready, not used yet | `IUDBEDR` |
| `boe.sonia` | SONIA | % a year | daily | 1997 | ready, not used yet | `IUDSOIA` |
<!-- end -->

## What else could be called

The database holds thousands of series, but offers no list to download. Look a code up in the [database](https://www.bankofengland.co.uk/boeapps/database/), then call it:

```python
import feeders

feeders.get("boe:IUDSOIA", start="2026-01-01")
feeders.get("boe:IUDSNPY=5Y,IUDMNPY=10Y", start="2026-01-01")  # several, with your own names
```

The same yield curve page has real, inflation and OIS curves. Those are not built in.

## Traps

- **`boe.curve` has the present month only**, and may be empty in the first days of a month. The full history is one 39 MB file, `glcnominalddata.zip`, on the [yield curve page](https://www.bankofengland.co.uk/statistics/yield-curves). For history use `boe.par-yields`.
- **It can lag.** On 29 December 2026 the newest curve was of 17 December.
- The Bank changed the data source of its curves with the figures of 18 December 2026, so a small step on that day is not a market move.
- The yield curve files fall under the narrower general terms. Ask before you pass them on. The par yields come from the database, which has the open licence.
