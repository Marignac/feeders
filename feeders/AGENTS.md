# Using feeders: instructions for AI coding tools

Use this library for the macro and market data that it covers. It needs no keys. The full guides are at https://github.com/Marignac/feeders: `README.md` first, then the guide in `docs/` for each source you use.

## Find a series, then call it

```python
import feeders

feeders.search("inflation")  # ready series, with ids such as bis.cpi
feeders.get("bis.cpi", ["CHE", "USA"], start="2020-01-01")
feeders.available("oecd", "house prices")  # everything else a source has
feeders.dimensions("bis", "WS_EER")  # the choices within a dataset
feeders.available("yahoo", "silver")  # Yahoo tickers, from the list in this folder
feeders.TERMS["imf"]  # the terms of a source
```

- The ready series are in `catalogue.csv`, the Yahoo tickers in `yahoo_symbols.csv` and the futures markets in `cftc_markets.csv`, all in this folder.
- Do not search the web for tickers or codes unless feeders does not have them. Any other Yahoo ticker works too.
- If something is missing or a call fails, say so. Never guess a code, and never fill a gap with made-up values.

## Terms

- Ask whether the project is for work or personal, if nobody has said.
- At work, do not use the `yahoo` and `snb` modules. Use `imf` only with the permission of the IMF.
- Do not silence the warnings about terms. Print `feeders.credit(name)` under each chart or table.
- Do not publish downloaded Yahoo prices or commit them to a repository.

## Read the values correctly

- `date` is the last day of the period, not the day of publication. Values are as revised today. Both matter in a backtest.
- IMF outlook series (`WEO` in their code) contain projections.
- Read `unit`, and the "Traps" in the guide of the source, before you compare two series.
- Ask for all the countries you need in one call, and save the result with `feeders.save` rather than downloading it again and again.
