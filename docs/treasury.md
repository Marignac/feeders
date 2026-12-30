# US Treasury

The official daily US par yield curve, the real curve and bill rates. No key.

## May I use it at work?

<!-- terms -->
**Use at work: Yes.** A work of the US government, so free of copyright in the US. No page with terms for these files was found.

- Publisher: U.S. Department of the Treasury
- Credit line: "Source: U.S. Department of the Treasury, accessed" and the date. `feeders.credit(name)` writes it.
- [Terms](https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics), read on 2026-12-29. This is a reading, not legal advice.
<!-- end -->

## Call it

```python
import feeders

curve = feeders.get("treasury.curve", start="2026-01-01")  # item = 1M ... 30Y
real = feeders.get("treasury.curve-real", start="2026-01-01")
```

## What is ready

<!-- series -->
| Call it as | What | Unit | How often | Since | Status | Code at the source |
| --- | --- | --- | --- | --- | --- | --- |
| `treasury.curve` | US par yields. Government bonds. One request for each year. Since 1990 | % a year | daily | 1990 | used | `daily_treasury_yield_curve` |
| `treasury.curve-real` | US par yields after inflation. Government bonds. One request for each year. Since 2003 | % a year | daily | 2003 | used | `daily_treasury_real_yield_curve` |
| `treasury.bills` | US Treasury bills, coupon equivalent. One request for each year. Since 2002 | % a year | daily | 2002 | ready, not used yet | `daily_treasury_bill_rates` |
<!-- end -->

## What else could be called

Two more tables on the same page, with long-term averages:

```python
import feeders

feeders.available("treasury")
feeders.get("treasury:daily_treasury_long_term_rate", start="2026-01-01")
```

Auctions, debt and cash of the Treasury are on another site, fiscaldata.treasury.gov, which is not built in.

## Traps

- **Give a start date.** The site has one file for each year, so the whole history since 1990 means about 37 requests.
- **Par yields** on a bond basis (interest twice a year), read from a fitted curve. They are not the yields of traded bonds.
- Maturities came and went: the 1.5-month and 4-month points are recent, the 20-year and 30-year have gaps.
- `treasury.bills` gives the coupon equivalent, comparable with the curve. The bank discount rate is left out on purpose.
