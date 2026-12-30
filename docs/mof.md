# Japan, Ministry of Finance

Par yields of Japanese government bonds, 1 to 40 years, every trading day since 1974. No key.

## May I use it at work?

<!-- terms -->
**Use at work: Yes.** Public Data License 1.0: commercial use is allowed with the source named.

- Publisher: Ministry of Finance, Japan
- Credit line: "Source: Ministry of Finance, Japan, accessed" and the date. `feeders.credit(name)` writes it.
- [Terms](https://www.mof.go.jp/english/about_mof/notice/index.html), read on 2026-12-29. This is a reading, not legal advice.
<!-- end -->

## Call it

```python
import feeders

curve = feeders.get("mof.curve", start="2020-01-01")  # item = 1Y ... 40Y
```

## What is ready

<!-- series -->
| Call it as | What | Unit | How often | Since | Status | Code at the source |
| --- | --- | --- | --- | --- | --- | --- |
| `mof.curve` | Japanese par yields, 1 to 40 years. Government bonds. Since 1974 | % a year | daily | 1974 | used | `jgbcme` |
<!-- end -->

## What else could be called

Nothing more is built in. The ministry has this one table of yields.

## Traps

- Two files are joined: the history up to last month, and the present month.
- Long maturities start later than 1974. The 40-year bond is the youngest.
- Yields are compounded twice a year.
