# CFTC, Commitments of Traders

Who holds the open futures contracts in the US, by type of trader. Public domain. No key.

## May I use it at work?

<!-- terms -->
**Use at work: Yes.** Public domain. The CFTC asks to be named.

- Publisher: U.S. Commodity Futures Trading Commission
- Credit line: "Source: CFTC, Commitments of Traders, accessed" and the date. `feeders.credit(name)` writes it.
- [Terms](https://www.cftc.gov/WebPolicy/index.htm), read on 2026-12-29. This is a reading, not legal advice.
<!-- end -->

## Call it

```python
import feeders

funds = feeders.get("cftc.financial", ["ES", "ZN", "6E"], start="2024-01-01")
net = [r for r in funds if r.item == "leveraged.net"]
oil = feeders.get("cftc.disaggregated", ["CL"], start="2024-01-01")  # item managed_money.net
```

## What is ready

The areas are futures markets, 49 of them with short names in [cftc_markets.csv](../feeders/cftc_markets.csv). Each group has the items `.long`, `.short` and `.net`, and each market has `open_interest`. Futures only, options not included.

| Table | Groups | Markets |
| --- | --- | --- |
| `cftc.legacy` | `noncommercial`, `commercial`, `small` | all |
| `cftc.disaggregated` | `producer`, `swap_dealer`, `managed_money`, `other`, `small` | commodities |
| `cftc.financial` | `dealer`, `asset_manager`, `leveraged`, `other`, `small` | indices, rates, currencies |

<!-- series -->
| Call it as | What | Unit | How often | Since | Status | Code at the source |
| --- | --- | --- | --- | --- | --- | --- |
| `cftc.legacy` | Positions in two groups, since 1986. Futures positioning, Commitments of Traders (COT) | contracts | weekly | 1986 | used | `6dca-aqww` |
| `cftc.disaggregated` | Positions in commodities by type of trader, since 2006. Futures positioning, Commitments of Traders (COT) | contracts | weekly | 2006 | used | `72hh-3qpy` |
| `cftc.financial` | Positions in index, rate and currency futures by type of trader, since 2006. Futures positioning, Commitments of Traders (COT) | contracts | weekly | 2006 | used | `gpe5-46if` |
<!-- end -->

## What else could be called

Every other market in these three tables, by its six-character code:

```python
import feeders
from feeders.sources import cftc

cftc.all_markets()  # every code with its name
feeders.get("cftc.legacy", ["13874A"], start="2026-01-01")
feeders.available("cftc")  # all tables, also with options
```

The tables that include options can be listed, but not read yet.

## Traps

- **Positions are counted before they are published.** `date` is the day of the count. The usual weekly report counts on Tuesday and comes out on Friday after the close. In a backtest use `published`, never `date`.
- `published` is exact since September 2022. Before, it is empty, because the CFTC does not say.
- **Twice a week since 14 December 2026.** Code that assumes seven days between two rows is wrong from then on.
- Codes were reused: `6E` before 1999 was the European Currency Unit, so it is left out. Twelve reports from 1986 to 1992 with negative contracts are left out as well.
- Leveraged funds are often short treasuries against bonds they own. A net short is not always a view on rates.
