# BIS, Bank for International Settlements

The bank of the central banks. Best free source for effective exchange rates, policy rates by day, credit, house prices and debt service. No key.

## May I use it at work?

<!-- terms -->
**Use at work: Yes.** Allowed with the BIS named. No extra charge to your users for the statistics.

- Publisher: Bank for International Settlements
- Credit line: "Source: Bank for International Settlements, accessed" and the date. `feeders.credit(name)` writes it.
- [Terms](https://data.bis.org/help/legal), read on 2026-12-29. This is a reading, not legal advice.
<!-- end -->

## Call it

```python
import feeders

reer = feeders.get("bis.reer", ["CHE", "USA", "BRA"], start="2015-01-01")
rates = feeders.get("bis.policy-rate-daily", ["CHE", "USA"], start="2022-01-01")
credit = feeders.get("bis.credit-private", ["CHE"])
```

## What is ready

`bis.reer` is the broad real effective exchange rate. The others are ready and tested, but none of our tools uses them yet.

<!-- series -->
| Call it as | What | Unit | How often | Since | Status | Code at the source |
| --- | --- | --- | --- | --- | --- | --- |
| `bis.reer` | Real effective exchange rate, broad. 64 economies. Not the same index as the one of the IMF | 2020 = 100 | monthly | 1994 | used | `WS_EER?FREQ=M&EER_TYPE=R&EER_BASKET=B` |
| `bis.reer-narrow` | Real effective exchange rate, narrow. 27 economies, longer history | 2020 = 100 | monthly | 1964 | ready, not used yet | `WS_EER?FREQ=M&EER_TYPE=R&EER_BASKET=N` |
| `bis.neer` | Nominal effective exchange rate, broad | 2020 = 100 | monthly | 1994 | ready, not used yet | `WS_EER?FREQ=M&EER_TYPE=N&EER_BASKET=B` |
| `bis.neer-daily` | Nominal effective exchange rate, broad, daily | 2020 = 100 | daily | 1996 | ready, not used yet | `WS_EER?FREQ=D&EER_TYPE=N&EER_BASKET=B` |
| `bis.policy-rate` | Policy rate at the end of the month | % a year | monthly | 1945 | ready, not used yet | `WS_CBPOL?FREQ=M` |
| `bis.policy-rate-daily` | Policy rate by day. The best free daily history of policy rates here | % a year | daily | 1945 | ready, not used yet | `WS_CBPOL?FREQ=D` |
| `bis.credit-total` | Credit to the whole non-financial sector | % of GDP | quarterly | 1947 | ready, not used yet | `WS_TC?FREQ=Q&TC_BORROWERS=C&TC_LENDERS=A&VALUATION=M&UNIT_TYPE=770&TC_ADJUST=A` |
| `bis.credit-private` | Credit to the private non-financial sector | % of GDP | quarterly | 1947 | ready, not used yet | `WS_TC?FREQ=Q&TC_BORROWERS=P&TC_LENDERS=A&VALUATION=M&UNIT_TYPE=770&TC_ADJUST=A` |
| `bis.credit-households` | Credit to households | % of GDP | quarterly | 1947 | ready, not used yet | `WS_TC?FREQ=Q&TC_BORROWERS=H&TC_LENDERS=A&VALUATION=M&UNIT_TYPE=770&TC_ADJUST=A` |
| `bis.credit-companies` | Credit to companies | % of GDP | quarterly | 1947 | ready, not used yet | `WS_TC?FREQ=Q&TC_BORROWERS=N&TC_LENDERS=A&VALUATION=M&UNIT_TYPE=770&TC_ADJUST=A` |
| `bis.credit-government` | Credit to government. At nominal value | % of GDP | quarterly | 1947 | ready, not used yet | `WS_TC?FREQ=Q&TC_BORROWERS=G&TC_LENDERS=A&VALUATION=N&UNIT_TYPE=770&TC_ADJUST=A` |
| `bis.credit-gap` | Credit-to-GDP gap. Ratio minus its long-run trend. Above 10 is a usual warning level of the BIS | points of GDP | quarterly | 1957 | ready, not used yet | `WS_CREDIT_GAP?CG_DTYPE=C` |
| `bis.debt-service` | Debt service ratio, private sector | % of income | quarterly | 1999 | ready, not used yet | `WS_DSR?DSR_BORROWERS=P` |
| `bis.house-prices-real` | House prices after inflation | 2010 = 100 | quarterly | 1947 | ready, not used yet | `WS_SPP?VALUE=R&UNIT_MEASURE=628` |
| `bis.house-prices` | House prices | 2010 = 100 | quarterly | 1927 | ready, not used yet | `WS_SPP?VALUE=N&UNIT_MEASURE=628` |
| `bis.cpi` | Consumer prices. Inflation. Long histories | % over a year | monthly | 1914 | ready, not used yet | `WS_LONG_CPI?FREQ=M&UNIT_MEASURE=771` |
| `bis.fx` | Currency per US dollar, daily. Exchange rate | local currency | daily | 1945 | ready, not used yet | `WS_XRU?FREQ=D&COLLECTION=A` |
| `bis.central-bank-assets` | Total assets of central banks | % of GDP | quarterly | 1947 | ready, not used yet | `WS_CBTA?FREQ=Q&UNIT_MEASURE=XDF_R_B1GQ&TRANSFORMATION=B` |
| `bis.central-bank-assets-usd` | Total assets of central banks in dollars. Without the US, which the BIS files under UNIT_MEASURE=XDC | US dollars | monthly | 1945 | ready, not used yet | `WS_CBTA?FREQ=M&UNIT_MEASURE=USD&TRANSFORMATION=B` |
| `bis.global-liquidity-usd` | Dollar credit to non-banks outside the US. Area 3P is every country outside the US | US dollars | quarterly | 1999 | ready, not used yet | `WS_GLI?CURR_DENOM=USD&BORROWERS_SECTOR=N&LENDERS_SECTOR=A&L_POS_TYPE=I&L_INSTR=B&UNIT_MEASURE=USD` |
<!-- end -->

## What else could be called

All 27 datasets, among them international banking, debt securities, derivatives, commercial property and payments.

```python
import feeders

feeders.available("bis")  # the 27 datasets
feeders.dimensions("bis", "WS_EER")  # the choices within one
feeders.get("bis:WS_EER?FREQ=M&EER_TYPE=N&EER_BASKET=N", ["CHE"])
```

A code is `DATASET?DIMENSION=VALUE&DIMENSION=VALUE`. Dimensions that you leave open appear in the `item` of each row, joined by dots. The datasets marked "(large)" have not been tried and may be over the 200 MB limit in `feeders/web.py`.

## Traps

- **Whole files.** Each call downloads the complete dataset, which takes some seconds. Further calls within ten minutes reuse it.
- The BIS also has a query service, stats.bis.org. It answered "not available" all day on 2026-12-29, so the code uses the files only.
- **Policy rates of euro members** end when they joined the euro, 1998 for Germany. Use `EMU` afterwards.
- **Policy rate** follows the choice of each central bank. For the US the BIS takes one figure for a target *range*, so read the notes of the BIS before you compare small differences.
- **Central bank assets in dollars** lack the US. `bis.central-bank-assets`, in % of GDP, has it.
- **Global liquidity** uses groups as areas: `3P` is every country outside the US.
- Units are converted, so billions arrive as full dollars.
