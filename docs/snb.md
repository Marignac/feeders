# Switzerland, National Bank

The Swiss ten-year zero-coupon yield by day. **For private use only.**

## May I use it at work?

<!-- terms -->
**Use at work: No.** Allowed for non-commercial purposes only. At work, use oecd.yield-10y for Switzerland.

- Publisher: Swiss National Bank
- Credit line: "Source: Swiss National Bank, accessed" and the date. `feeders.credit(name)` writes it.
- [Terms](https://www.snb.ch/en/srv/disclaimer_copyright), read on 2026-12-29. This is a reading, not legal advice.
<!-- end -->

## Call it

```python
import feeders

swiss = feeders.get("snb.yield-10y")
```

## What is ready

**At work, use `oecd.yield-10y` with `CHE` (monthly) in place of this.** For the Swiss policy rate, use `bis.policy-rate-daily`.

<!-- series -->
| Call it as | What | Unit | How often | Since | Status | Code at the source |
| --- | --- | --- | --- | --- | --- | --- |
| `snb.yield-10y` | Swiss 10-year zero-coupon yield. Government bonds. About the last year only. NOT for work: see the guide | % a year | daily | 2025 | used | `interestRates.xlsx` |
<!-- end -->

## What else could be called

The [SNB data portal](https://data.snb.ch) has many tables with an interface of its own. They are not built in, because the terms allow non-commercial use only. The SNB's news feed is in [news](news.md).

## Traps

- About one year of history only, so store it yourself if you want more.
- The file is an Excel sheet made for people. If the SNB moves a column, the code stops with an error rather than returning another number.
