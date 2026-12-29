# May I use it at work?

Read on 2026-12-29 by an engineer, not a lawyer. For anything that goes to clients, let compliance confirm it. The guide of each source has the link to its terms.

<!-- overview -->
| Source | Guide | Ready series | Use at work | In short |
| --- | --- | --- | --- | --- |
| Bank for International Settlements | [bis](bis.md) | 20 | Yes | Allowed with the BIS named. No extra charge to your users for the statistics. |
| Bank of England | [boe](boe.md) | 4 | Yes | Database: Open Government Licence, some exchange rates excluded. The yield curve files refer to the general terms, which are narrower, so ask before you redistribute those. |
| Deutsche Bundesbank | [bundesbank](bundesbank.md) | 5 | Yes | Free, also commercially, if the source is named and the values are unchanged. |
| U.S. Commodity Futures Trading Commission | [cftc](cftc.md) | 3 | Yes | Public domain. The CFTC asks to be named. |
| European Central Bank | [ecb](ecb.md) | 6 | Yes | Free, also commercially, if the source is named and the values are unchanged. |
| International Monetary Fund | [imf](imf.md) | 33 | Only with permission, ask first | Reuse with credit is allowed, but commercial reuse needs a yes from copyright@imf.org first. Bulk download by a program needs permission too. |
| Ministry of Finance, Japan | [mof](mof.md) | 1 | Yes | Public Data License 1.0: commercial use is allowed with the source named. |
| OECD | [oecd](oecd.md) | 4 | Yes | Any use, also commercial, with credit. Parts may belong to others. Read in a stored copy of March 2024, because the present page could not be read. |
| Reserve Bank of Australia | [rba](rba.md) | 1 | Yes | Financial data may be used commercially, without implying endorsement. Tell customers that the data is free at the RBA if you charge for access. |
| Swiss National Bank | [snb](snb.md) | 1 | **No** | Allowed for non-commercial purposes only. At work, use oecd.yield-10y for Switzerland. |
| Tesouro Nacional, Brazil | [tesouro](tesouro.md) | 1 | Yes | Open Database License: name the source, and share a database made from it alike. |
| U.S. Department of the Treasury | [treasury](treasury.md) | 3 | Yes | A work of the US government, so free of copyright in the US. No page with terms for these files was found. |
| The World Bank | [worldbank](worldbank.md) | 41 | Yes | CC BY 4.0 unless an indicator says otherwise in its description. |
| Yahoo Finance | [yahoo](yahoo.md) | 1 | **No** | The terms forbid automated collection and any commercial purpose without written permission (sections 2(d), 2(e) and 2(h)). |
<!-- end -->

## What this means in practice

- **Go ahead, with the credit line:** BIS, ECB, Bundesbank, OECD, World Bank, Bank of England (database), Japan, Australia, Brazil, US Treasury, CFTC.
- **Ask first:** IMF. Write to copyright@imf.org, say what you build and who sees it.
- **Not at work:** SNB and Yahoo.

`feeders.get` gives a warning, once in each program, when you call one of the last three.

## The same figure from a source without restrictions

| Instead of | Use | Difference |
| --- | --- | --- |
| `snb.yield-10y` | `oecd.yield-10y`, area `CHE` | monthly average in place of daily |
| `imf.cpi` | `bis.cpi` | fewer countries |
| `imf.policy-rate` | `bis.policy-rate` | fewer countries |
| `imf.reer` | `bis.reer` | other basket, 2020 = 100 |
| `imf.bond-yield` | `oecd.yield-10y` | fewer countries, one definition |
| `imf.fx` | `bis.fx` | daily in place of monthly |
| `imf.commodities` | `worldbank.commodities` | other list of goods |
| `imf.gdp-growth` | `worldbank.gdp-growth` | no projections |
| `imf.debt` | `bis.credit-government` | quarterly, fewer countries |
| `yahoo.prices` | the licensed source of your company | |

## Left out on purpose

- **FRED** (St. Louis Fed): its terms forbid storage and use in machine learning. Much of what it shows comes from sources that are here.
- **Bank of Canada** yield curve: belongs to CanDeal. **ANBIMA** and **AsianBondsOnline**: their terms do not fit.
