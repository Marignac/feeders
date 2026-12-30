# World Bank

Yearly indicators for about 217 economies and some 50 groups, from 1960, and the Pink Sheet of monthly commodity prices. No key. One request brings every country and every year.

## May I use it at work?

<!-- terms -->
**Use at work: Yes.** CC BY 4.0 unless an indicator says otherwise in its description.

- Publisher: The World Bank
- Credit line: "Source: The World Bank, CC BY 4.0, accessed" and the date. `feeders.credit(name)` writes it.
- [Terms](https://www.worldbank.org/ext/en/legal/terms-conditions/datasets), read on 2026-12-29. This is a reading, not legal advice.
<!-- end -->

## Call it

```python
import feeders

debt = feeders.get("worldbank.external-debt-gdp", ["BRA", "TUR", "ZAF"], start="2000-01-01")
everyone = feeders.get("worldbank.population")  # all economies
prices = feeders.get("worldbank.commodities", start="2020-01-01")  # item = the commodity
```

## What is ready

<!-- series -->
| Call it as | What | Unit | How often | Since | Status | Code at the source |
| --- | --- | --- | --- | --- | --- | --- |
| `worldbank.gdp-growth` | Real GDP growth | % a year | yearly | 1961 | used | `NY.GDP.MKTP.KD.ZG` |
| `worldbank.gdp-usd` | GDP | US dollars | yearly | 1960 | used | `NY.GDP.MKTP.CD` |
| `worldbank.gdp-local` | GDP in local currency. Not comparable between countries | local currency | yearly | 1960 | used | `NY.GDP.MKTP.CN` |
| `worldbank.gdp-real` | Real GDP | US dollars of 2015 | yearly | 1960 | used | `NY.GDP.MKTP.KD` |
| `worldbank.gdp-capita` | GDP per person | US dollars | yearly | 1960 | used | `NY.GDP.PCAP.CD` |
| `worldbank.investment` | Investment | % of GDP | yearly | 1960 | used | `NE.GDI.TOTL.ZS` |
| `worldbank.savings` | Gross savings | % of GDP | yearly | 1960 | used | `NY.GNS.ICTR.ZS` |
| `worldbank.manufacturing` | Manufacturing | % of GDP | yearly | 1960 | used | `NV.IND.MANF.ZS` |
| `worldbank.cpi` | Consumer prices. Inflation | % a year | yearly | 1960 | used | `FP.CPI.TOTL.ZG` |
| `worldbank.unemployment` | Unemployment. International Labour Organization model, comparable between countries | % of labour force | yearly | 1991 | used | `SL.UEM.TOTL.ZS` |
| `worldbank.budget-central` | Budget balance, central government. More countries, narrower definition | % of GDP | yearly | 1972 | used | `GC.NLD.TOTL.GD.ZS` |
| `worldbank.debt-central` | Debt, central government. More countries, narrower definition | % of GDP | yearly | 1970 | used | `GC.DOD.TOTL.GD.ZS` |
| `worldbank.current-account` | Current account | % of GDP | yearly | 1960 | used | `BN.CAB.XOKA.GD.ZS` |
| `worldbank.exports` | Exports of goods and services | US dollars | yearly | 1960 | used | `NE.EXP.GNFS.CD` |
| `worldbank.imports` | Imports of goods and services | US dollars | yearly | 1960 | used | `NE.IMP.GNFS.CD` |
| `worldbank.fuel-exports` | Fuel exports. Our calculation: fuel share times goods exports | US dollars | yearly | 1962 | used | `TX.VAL.FUEL.ZS.UN%TX.VAL.MRCH.CD.WT` |
| `worldbank.fuel-imports` | Fuel imports. Our calculation: fuel share times goods imports | US dollars | yearly | 1962 | used | `TM.VAL.FUEL.ZS.UN%TM.VAL.MRCH.CD.WT` |
| `worldbank.fdi` | Foreign direct investment, net inflow | US dollars | yearly | 1970 | used | `BX.KLT.DINV.CD.WD` |
| `worldbank.fdi-gdp` | Foreign direct investment, net inflow | % of GDP | yearly | 1970 | used | `BX.KLT.DINV.WD.GD.ZS` |
| `worldbank.remittances` | Remittances received | % of GDP | yearly | 1970 | used | `BX.TRF.PWKR.DT.GD.ZS` |
| `worldbank.reserves` | Currency reserves with gold | US dollars | yearly | 1960 | used | `FI.RES.TOTL.CD` |
| `worldbank.reserves-months` | Reserves | months of imports | yearly | 1960 | used | `FI.RES.TOTL.MO` |
| `worldbank.external-debt-gdp` | External debt. Our calculation. Low and middle income countries only | % of GDP | yearly | 1970 | used | `DT.DOD.DECT.CD/NY.GDP.MKTP.CD` |
| `worldbank.external-debt` | External debt. Low and middle income countries only | US dollars | yearly | 1970 | used | `DT.DOD.DECT.CD` |
| `worldbank.short-debt` | Short-term debt | % of reserves | yearly | 1970 | used | `DT.DOD.DSTC.IR.ZS` |
| `worldbank.real-rate` | Real lending rate | % a year | yearly | 1961 | used | `FR.INR.RINR` |
| `worldbank.market-cap` | Stock market value | % of GDP | yearly | 1975 | used | `CM.MKT.LCAP.GD.ZS` |
| `worldbank.credit` | Credit to the private sector | % of GDP | yearly | 1960 | used | `FS.AST.PRVT.GD.ZS` |
| `worldbank.money` | Broad money | % of GDP | yearly | 1960 | used | `FM.LBL.BMNY.GD.ZS` |
| `worldbank.bad-loans` | Bad bank loans | % of loans | yearly | 2000 | used | `FB.AST.NPER.ZS` |
| `worldbank.fx` | Currency per US dollar average. Exchange rate. Higher means a weaker currency | local currency | yearly | 1960 | used | `PA.NUS.FCRF` |
| `worldbank.reer` | Real effective exchange rate | 2010 = 100 | yearly | 1979 | used | `PX.REX.REER` |
| `worldbank.ppp` | Purchasing power parity rate | local currency per international dollar | yearly | 1990 | used | `PA.NUS.PPP` |
| `worldbank.population` | Population | people | yearly | 1960 | used | `SP.POP.TOTL` |
| `worldbank.over-65` | Aged 65 and over | % of population | yearly | 1960 | used | `SP.POP.65UP.TO.ZS` |
| `worldbank.life` | Life expectancy | years | yearly | 1960 | used | `SP.DYN.LE00.IN` |
| `worldbank.gini` | Income inequality, Gini index | 0 to 100 | yearly | 1963 | used | `SI.POV.GINI` |
| `worldbank.fdi-net` | Foreign direct investment, net. Positive means that money leaves the country | US dollars | yearly | 1960 | used | `BN.KLT.DINV.CD` |
| `worldbank.unemployment-national` | Unemployment, national definition | % of labour force | yearly | 1960 | used | `SL.UEM.TOTL.NE.ZS` |
| `worldbank.external-debt-quarterly` | External debt as each country reports it. Quarterly External Debt Statistics. Includes high-income countries that report | US dollars | quarterly | 1998 | used | `DT.DOD.DECT.CD.AR.US@22` |
| `worldbank.commodities` | Commodity prices, the Pink Sheet, about 70 series. Oil and gas and metals and grains. Monthly averages. Never compute trading returns from them | see item | monthly | 1960 | used | `pink-sheet` |
<!-- end -->

## What else could be called

About 1,500 indicators in the main database, World Development Indicators, and about 70 other databases.

```python
import feeders
from feeders.sources import worldbank

feeders.available("worldbank", "renewable")  # search the main database
feeders.get("worldbank:EG.FEC.RNEW.ZS", ["CHE"])  # call any indicator by its code
feeders.available("worldbank", "database governance")  # the other databases have a number
worldbank.indicators(3)  # what database 3 holds
feeders.get("worldbank:GOV_WGI_GE.EST@3", ["CHE"])  # CODE@DATABASE
feeders.get("worldbank:FS.AST.PRVT.GD.ZS%NY.GDP.MKTP.CD", ["CHE"])  # A percent of B
feeders.get("worldbank:DT.DOD.DECT.CD/NY.GDP.MKTP.CD", ["BRA"])  # A as a percentage of B
```

## Traps

- **Groups are in the answer.** Without `areas` you also get WLD, EUU, "high income" and so on. For countries only, keep the areas that are in `feeders.countries()`.
- **Short answers.** The World Bank sometimes returns a stored answer with only the latest years. We saw 5 years in place of 66 on 2026-12-29, for two indicators. The code names the years and refuses an answer that does not begin in 1960. This check covers the main database, not `CODE@DATABASE`.
- **0 can mean missing.** Ready series known to have this are cleaned (`zero` in the catalogue). Raw codes are not.
- **Somalia's** central government balance and debt reach 1.2 million percent of GDP. They are left out.
- **Foreign direct investment, net** (`fdi-net`) is positive when money *leaves*. The `fdi` series is an inflow.
- **External debt** covers low and middle income countries only. `external-debt-quarterly` has high-income countries too, by another definition, so do not join the two.
- **Central government** debt is narrower than the general government debt of the IMF.
- **Pink Sheet:** monthly averages, so never compute trading returns from them. Its web address changes about once a year. If it fails, copy the new link from the [commodity page](https://www.worldbank.org/en/research/commodity-markets) into `PINK_SHEET` in `feeders/sources/worldbank.py`.
