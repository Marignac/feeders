# ECB, European Central Bank

Daily euro area yield curves, reference exchange rates and policy rates. No key.

## May I use it at work?

<!-- terms -->
**Use at work: Yes.** Free, also commercially, if the source is named and the values are unchanged.

- Publisher: European Central Bank
- Credit line: "Source: ECB statistics, accessed" and the date. `feeders.credit(name)` writes it.
- [Terms](https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html), read on 2026-12-29. This is a reading, not legal advice.
<!-- end -->

## Call it

```python
import feeders

curve = feeders.get("ecb.curve-aaa", start="2026-01-01")  # item = 1Y ... 30Y
fx = feeders.get("ecb.fx", start="2026-01-01")  # item = USD, CHF, ...
estr = feeders.get("ecb.estr", start="2026-01-01")
```

## What is ready

<!-- series -->
| Call it as | What | Unit | How often | Since | Status | Code at the source |
| --- | --- | --- | --- | --- | --- | --- |
| `ecb.curve-all` | Euro area par yields, all governments. Government bonds | % a year | daily | 2004 | used | `YC/B.U2.EUR.4F.G_N_C.SV_C_YM.PY_1Y+PY_2Y+PY_3Y+PY_5Y+PY_7Y+PY_10Y+PY_15Y+PY_20Y+PY_30Y` |
| `ecb.curve-aaa` | Euro area par yields, AAA governments. Government bonds | % a year | daily | 2004 | used | `YC/B.U2.EUR.4F.G_N_A.SV_C_YM.PY_1Y+PY_2Y+PY_3Y+PY_5Y+PY_7Y+PY_10Y+PY_15Y+PY_20Y+PY_30Y` |
| `ecb.fx` | Reference rates, currency per euro. Exchange rate. Fixed at 14:15 in Frankfurt. Not for trading, says the ECB | per euro | daily | 1999 | used | `EXR/D.AUD+BRL+CAD+CHF+CNY+CZK+DKK+GBP+HKD+HUF+IDR+ILS+INR+ISK+JPY+KRW+MXN+MYR+NOK+NZD+PHP+PLN+RON+SEK+SGD+THB+TRY+USD+ZAR.EUR.SP00.A` |
| `ecb.deposit-rate` | Deposit facility rate. Policy rate of the central bank | % a year | daily | 1999 | ready, not used yet | `FM/D.U2.EUR.4F.KR.DFR.LEV` |
| `ecb.refinancing-rate` | Main refinancing rate. Policy rate of the central bank | % a year | daily | 1999 | ready, not used yet | `FM/D.U2.EUR.4F.KR.MRR_FR.LEV` |
| `ecb.estr` | Euro short-term rate (€STR) | % a year | daily | 2019 | ready, not used yet | `EST/B.EU000A2X2A25.WT` |
<!-- end -->

## What else could be called

About 100 datasets: balance sheets of banks, lending surveys, harmonised prices, money, balance of payments, securities.

```python
import feeders

feeders.available("ecb", "bank lending")  # find a dataset
feeders.dimensions("ecb", "EXR")  # its dimensions, in the order of the key
feeders.get("ecb:EXR/D.USD.EUR.SP00.A", start="2026-01-01")
```

A code is `DATASET/KEY`. The key has one value for each dimension, separated by dots. The [ECB Data Portal](https://data.ecb.europa.eu) shows the key of every series. A raw code must cover one series only.

## Traps

- **Par yields**, the coupon of a bond at price 100. German and UK curves here are zero-coupon yields. They differ by some hundredths when the curve is steep.
- **All governments** (`curve-all`) contains credit risk of the weaker members. Use `curve-aaa` for the risk-free side.
- **Reference rates** are fixed at 14:15 Frankfurt time, for information only. They are currency per euro.
