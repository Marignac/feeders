# IMF, International Monetary Fund

The broadest source here: yearly outlook with projections, monthly prices, rates, reserves, trade, exchange rates and commodity prices. No key.

## May I use it at work?

<!-- terms -->
**Use at work: Only with permission, ask first.** Reuse with credit is allowed, but commercial reuse needs a yes from copyright@imf.org first. Bulk download by a program needs permission too.

- Publisher: International Monetary Fund
- Credit line: "Source: International Monetary Fund, accessed" and the date. `feeders.credit(name)` writes it.
- [Terms](https://www.imf.org/en/about/copyright-and-terms), read on 2026-12-29. This is a reading, not legal advice.
<!-- end -->

## Call it

```python
import feeders

growth = feeders.get("imf.gdp-growth", ["CHE", "USA", "DEU"], start="2015-01-01")
prices = feeders.get("imf.cpi", ["CHE", "USA"], start="2020-01-01")
copper = feeders.get("imf.commodities", start="2024-01-01")  # no countries needed here
```

## What is ready

You have to name the countries. The IMF forbids bulk downloads without permission, so the code does not offer them. The euro area is `EMU`.

<!-- series -->
| Call it as | What | Unit | How often | Since | Status | Code at the source |
| --- | --- | --- | --- | --- | --- | --- |
| `imf.gdp-growth` | Real GDP growth. Includes IMF projections, up to five years ahead | % a year | yearly | 1980 | used | `IMF.RES/WEO?INDICATOR=NGDP_RPCH&FREQUENCY=A` |
| `imf.gdp-capita-ppp` | GDP per person at purchasing power. Includes IMF projections, up to five years ahead | international dollars | yearly | 1980 | used | `IMF.RES/WEO?INDICATOR=PPPPC&FREQUENCY=A` |
| `imf.output-gap` | Output gap. Includes IMF projections, up to five years ahead | % of potential GDP | yearly | 1980 | used | `IMF.RES/WEO?INDICATOR=NGAP_NPGDP&FREQUENCY=A` |
| `imf.cpi` | Consumer prices. Inflation | % over a year | monthly | 1956 | used | `IMF.STA/CPI?INDEX_TYPE=CPI&COICOP_1999=_T&TYPE_OF_TRANSFORMATION=YOY_PCH_PA_PT&FREQUENCY=M` |
| `imf.cpi-outlook` | Consumer prices. Inflation. Includes IMF projections, up to five years ahead | % a year | yearly | 1980 | used | `IMF.RES/WEO?INDICATOR=PCPIPCH&FREQUENCY=A` |
| `imf.unemployment-outlook` | Unemployment. National definition. Includes IMF projections, up to five years ahead | % of labour force | yearly | 1980 | used | `IMF.RES/WEO?INDICATOR=LUR&FREQUENCY=A` |
| `imf.unemployment` | Unemployment | % of labour force | monthly | 1950 | used | `IMF.STA/LS?INDICATOR=U&TYPE_OF_TRANSFORMATION=PT&FREQUENCY=M` |
| `imf.budget` | Budget balance. General government. Includes IMF projections, up to five years ahead | % of GDP | yearly | 1980 | used | `IMF.RES/WEO?INDICATOR=GGXCNL_NGDP&FREQUENCY=A` |
| `imf.primary` | Budget balance before interest. General government. Includes IMF projections, up to five years ahead | % of GDP | yearly | 1980 | used | `IMF.RES/WEO?INDICATOR=GGXONLB_NGDP&FREQUENCY=A` |
| `imf.debt` | Government gross debt. General government. Includes IMF projections, up to five years ahead | % of GDP | yearly | 1980 | used | `IMF.RES/WEO?INDICATOR=GGXWDG_NGDP&FREQUENCY=A` |
| `imf.net-debt` | Government net debt. General government. Includes IMF projections, up to five years ahead | % of GDP | yearly | 1980 | used | `IMF.RES/WEO?INDICATOR=GGXWDN_NGDP&FREQUENCY=A` |
| `imf.current-account` | Current account. Includes IMF projections, up to five years ahead | % of GDP | yearly | 1980 | used | `IMF.RES/WEO?INDICATOR=BCA_NGDPD&FREQUENCY=A` |
| `imf.exports` | Goods exports | US dollars | monthly | 2006 | used | `IMF.STA/ITG?INDICATOR=XG&TYPE_OF_TRANSFORMATION=FOB_USD&FREQUENCY=M` |
| `imf.imports` | Goods imports | US dollars | monthly | 2006 | used | `IMF.STA/ITG?INDICATOR=MG&TYPE_OF_TRANSFORMATION=CIF_USD&FREQUENCY=M` |
| `imf.reserves` | Currency reserves with gold | US dollars | monthly | 1950 | used | `IMF.STA/IL?INDICATOR=TRGMV_REVS&UNIT=USD&FREQUENCY=M` |
| `imf.policy-rate` | Policy rate | % a year | monthly | 1982 | used | `IMF.STA/MFS_IR?INDICATOR=MFS166_RT_PT_A_PT&FREQUENCY=M` |
| `imf.tbill` | Treasury bill rate. Maturity differs by country | % a year | monthly | 1950 | used | `IMF.STA/MFS_IR?INDICATOR=GSTBILY_RT_PT_A_PT&FREQUENCY=M` |
| `imf.bond-yield` | Government bond yield. Maturity differs by country, usually long | % a year | monthly | 1953 | used | `IMF.STA/MFS_IR?INDICATOR=S13BOND_RT_PT_A_PT&FREQUENCY=M` |
| `imf.money-market` | Money market rate | % a year | monthly | 1954 | used | `IMF.STA/MFS_IR?INDICATOR=MMRT_RT_PT_A_PT&FREQUENCY=M` |
| `imf.deposit` | Bank deposit rate. Maturity differs by country | % a year | monthly | 1953 | used | `IMF.STA/MFS_IR?INDICATOR=MFS135_RT_PT_A_PT&FREQUENCY=M` |
| `imf.lending` | Bank lending rate | % a year | monthly | 1950 | used | `IMF.STA/MFS_IR?INDICATOR=MFS162_RT_PT_A_PT&FREQUENCY=M` |
| `imf.equities` | Share price index. Stock index | 2010 = 100 | monthly | 1970 | used | `IMF.STA/MFS_FMP?INDICATOR=EQTS&TYPE_OF_TRANSFORMATION=EOP_IX&FREQUENCY=M` |
| `imf.fx` | Currency per US dollar average. Exchange rate. Higher means a weaker currency | local currency | monthly | 1940 | used | `IMF.STA/ER?INDICATOR=XDC_USD&TYPE_OF_TRANSFORMATION=PA_RT&FREQUENCY=M` |
| `imf.reer` | Real effective exchange rate | 2010 = 100 | monthly | 1979 | used | `IMF.STA/EER?INDICATOR=REER_IX_RY2010_ACW_RCPI&FREQUENCY=M` |
| `imf.ppp` | Purchasing power parity rate. Includes IMF projections, up to five years ahead | local currency per international dollar | yearly | 1980 | used | `IMF.RES/WEO?INDICATOR=PPPEX&FREQUENCY=A` |
| `imf.cpi-harmonised` | Consumer prices, harmonised index (EU). Inflation. Use this one for the euro area | % over a year | monthly | 1997 | used | `IMF.STA/CPI?INDEX_TYPE=HICP&COICOP_1999=_T&TYPE_OF_TRANSFORMATION=YOY_PCH_PA_PT&FREQUENCY=M` |
| `imf.reserves-excluding-gold` | Currency reserves without gold | US dollars | monthly | 1950 | used | `IMF.STA/IL?INDICATOR=RXF11_REVS&UNIT=USD&FREQUENCY=M` |
| `imf.gdp-capita` | GDP per person. Includes IMF projections, up to five years ahead | US dollars | yearly | 1980 | used | `IMF.RES/WEO?INDICATOR=NGDPDPC&FREQUENCY=A` |
| `imf.gdp-real-quarterly` | Real GDP by quarter, seasonally adjusted. A level, so compute growth yourself. Some countries report only the unadjusted figure | local currency | quarterly | 1950 | used | `IMF.STA/QNEA?INDICATOR=B1GQ&PRICE_TYPE=Q&S_ADJUSTMENT=SA&TYPE_OF_TRANSFORMATION=XDC&FREQUENCY=Q` |
| `imf.gdp-real-quarterly-unadjusted` | Real GDP by quarter, not seasonally adjusted. Compare only with the same quarter a year before | local currency | quarterly | 1991 | used | `IMF.STA/QNEA?INDICATOR=B1GQ&PRICE_TYPE=Q&S_ADJUSTMENT=NSA&TYPE_OF_TRANSFORMATION=XDC&FREQUENCY=Q` |
| `imf.imports-partner` | Goods imports from the world, by partner statistics. Includes freight and insurance | US dollars | monthly | 1960 | used | `IMF.STA/IMTS?INDICATOR=MG_CIF_USD&COUNTERPART_COUNTRY=G001&FREQUENCY=M` |
| `imf.exports-mirror` | Goods the world reports buying from a country. The buyers' figures with freight, not the country's own exports | US dollars | monthly | 1960 | used | `IMF.STA/IMTS?INDICATOR=MG_CIF_USD&COUNTRY=G001&FREQUENCY=M` |
| `imf.commodities` | Commodity prices: copper, aluminium, iron ore, Brent, WTI, gold. Oil and metals. Monthly averages. Never compute trading returns from them. Units differ by commodity | US dollars | monthly | 1992 | used | `IMF.RES/PCPS?COUNTRY=G001&INDICATOR=PCOPP,PALUM,PIORECR,POILBRE,POILWTI,PGOLD&DATA_TRANSFORMATION=USD&FREQUENCY=M` |
<!-- end -->

## What else could be called

About 110 datasets: Fiscal Monitor, balance of payments, government finance, trade by partner, financial soundness and more.

```python
import feeders

feeders.available("imf", "fiscal")  # find a dataset, such as IMF.FAD/FM
feeders.dimensions("imf", "IMF.RES/WEO")  # its choices, such as INDICATOR
feeders.get("imf:IMF.RES/WEO?INDICATOR=LUR&FREQUENCY=A", ["CHE"])
```

A code is `AGENCY/DATASET?DIMENSION=VALUE&DIMENSION=VALUE`. Fix every dimension except the country. If one is left open and the answer would mix two series, you get an error that says so.

## Traps

- **Commercial reuse needs a yes from copyright@imf.org first.** Ask before anything built on this goes live at work. Often another source has the same: `worldbank.` for yearly figures, `bis.cpi`, `bis.policy-rate`, `bis.reer` and `oecd.` for monthly ones.
- **Projections.** Outlook series (their code has `WEO`) run to 2031. The rows do not say where the actual figures end, and for some countries even past years are estimates. For a backtest this is look-ahead, so do not use them there.
- **Missing countries.** Not every country reports every series. The yearly change of food prices has no figures for Switzerland, for example. A warning names the countries without values.
- **0 can mean missing.** Romania's bond yield is 0.0 in some months between 6 and 7. Ready series known to have this are cleaned.
- **Bond yields and bill rates** do not have the same maturity in every country.
- **Mirror exports** (`imf.exports-mirror`) are what the buyers report, with freight and insurance. They are not the exporter's own figures.
- **Effective exchange rate:** the IMF index (2010 = 100) and the BIS index (2020 = 100) have different baskets. Do not mix them.
