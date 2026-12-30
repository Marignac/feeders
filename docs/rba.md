# Australia, Reserve Bank

Daily yields of Australian government bonds. No key.

## May I use it at work?

<!-- terms -->
**Use at work: Yes.** Financial data may be used commercially, without implying endorsement. Tell customers that the data is free at the RBA if you charge for access.

- Publisher: Reserve Bank of Australia
- Credit line: "Source: Reserve Bank of Australia, accessed" and the date. `feeders.credit(name)` writes it.
- [Terms](https://www.rba.gov.au/copyright/), read on 2026-12-29. This is a reading, not legal advice.
<!-- end -->

## Call it

```python
import feeders

curve = feeders.get("rba.curve", start="2020-01-01")  # item = 2Y, 3Y, 5Y, 10Y
```

## What is ready

<!-- series -->
| Call it as | What | Unit | How often | Since | Status | Code at the source |
| --- | --- | --- | --- | --- | --- | --- |
| `rba.curve` | Australian yields, 2, 3, 5 and 10 years. Government bonds. Published once a week | % a year | daily | 2013 | used | `f2-data.csv` |
<!-- end -->

## What else could be called

About 120 statistical tables, each a CSV file: policy rates, exchange rates, credit, bank balance sheets, prices.

```python
import feeders

feeders.available("rba", "rates")
feeders.get("rba:f16-data.csv")  # a whole table, item = the RBA's series code
```

## Traps

- `rba.curve` is updated once a week, although the values are daily.
- A raw table returns all its columns, each with its own unit. Read the `unit` of each row.
