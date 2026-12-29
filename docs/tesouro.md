# Brazil, Tesouro Nacional

Yield of the fixed-rate government bond that is closest to ten years, by day, from the prices of Tesouro Direto. No key.

## May I use it at work?

<!-- terms -->
**Use at work: Yes.** Open Database License: name the source, and share a database made from it alike.

- Publisher: Tesouro Nacional, Brazil
- Credit line: "Source: Tesouro Nacional, ODbL, accessed" and the date. `feeders.credit(name)` writes it.
- [Terms](https://www.tesourotransparente.gov.br/ckan/dataset/df56aa42-484a-4a59-8184-7676580c81e3), read on 2026-12-29. This is a reading, not legal advice.
<!-- end -->

## Call it

```python
import feeders

brazil = feeders.get("tesouro.yield-10y", start="2015-01-01")
```

## What is ready

<!-- series -->
| Call it as | What | Unit | How often | Since | Status | Code at the source |
| --- | --- | --- | --- | --- | --- | --- |
| `tesouro.yield-10y` | Brazilian fixed-rate bond closest to ten years. The bond changes about every two years, and the yield can jump that day | % a year | daily | 2004 | used | `precotaxatesourodireto.csv` |
<!-- end -->

## What else could be called

The open data site has about 90 datasets on debt, spending and transfers, with Portuguese names. You can list them, but only the yield is built in:

```python
import feeders

feeders.available("tesouro", "divida")
```

The same file also holds inflation-linked and floating bonds. Reading them needs a small change in `feeders/sources/tesouro.py`.

## Traps

- **The bond changes about every two years**, when a new one is closer to ten years. The yield can jump that day without a market move.
- It is the rate offered to private investors in the morning, not the close of the wholesale market.
- The licence (ODbL) wants a database built from it to be shared alike. A chart or report only needs the credit.
