# Yahoo Finance, through yfinance

Daily prices of stocks, indices, funds, currencies and futures. Optional. **Not for work.** Nothing else in this repository needs it.

## May I use it at work?

<!-- terms -->
**Use at work: No.** The terms forbid automated collection and any commercial purpose without written permission (sections 2(d), 2(e) and 2(h)).

- Publisher: Yahoo Finance
- Credit line: "Prices: Yahoo Finance, accessed" and the date. `feeders.credit(name)` writes it.
- [Terms](https://legal.yahoo.com/xw/en/yahoo/terms/otos/index.html), read on 2026-12-29. This is a reading, not legal advice.
<!-- end -->

## Call it

```python
import feeders  # first: python -m pip install yfinance

rows = feeders.get("yahoo.prices", ["^GSPC", "CHFUSD=X"], start="2026-01-01")
close = [r for r in rows if r.item == "close"]
```

## What is ready

Yahoo's terms, sections 2(d), 2(e) and 2(h), forbid automated collection and any commercial purpose without written permission. yfinance is an unofficial library, not a product of Yahoo. For prices at work use the licensed source of your company.

The items are `open`, `high`, `low`, `close`, `volume`, `dividend` and `split`.

<!-- series -->
| Call it as | What | Unit | How often | Since | Status | Code at the source |
| --- | --- | --- | --- | --- | --- | --- |
| `yahoo.prices` | Daily prices of any Yahoo symbol. NOT for work: Yahoo forbids automated and commercial use. Needs yfinance | currency of the symbol | daily |  | used | `history` |
<!-- end -->

## What else could be called

Any Yahoo symbol works. We follow about 2,800, listed in [yahoo_symbols.csv](../feeders/yahoo_symbols.csv). The list began with [FinanceDatabase](https://github.com/JerBouma/FinanceDatabase) (MIT licence).

```python
import feeders
from feeders.sources import yahoo

feeders.available("yahoo", "silver")
yahoo.news("copper")  # headlines
```

yfinance itself also has option chains, company accounts and intraday prices.

## Traps

- **`=F` futures** join contracts at unknown days. Natural gas "fell" 47% on 2026-01-29 that way. Never compute returns from them.
- **Prices are adjusted for splits, not dividends.** Dividends are separate rows.
- **Units differ.** `GBp` is a penny and `USX` a US cent.
- The present day is left out, because its bar still changes.
- **Yahoo deletes.** Companies that were taken over and expired contracts disappear, so a test on today's symbols has survivorship bias.
- Yahoo answers "too many requests" quickly. The code waits one second between symbols.
