# News of central banks

Titles and links of press releases by the Federal Reserve, the ECB, the Bank of England and the SNB, from their public feeds. No key.

## Call it

```python
import feeders

for headline in feeders.news(days=7):
    print(headline.time, headline.source, headline.title, headline.link)
```

## May I use it at work?

The feeds are published for readers to subscribe to. We take the title and the link, not the text. The terms of the four sites were not checked for passing the feeds on, and the SNB's general terms allow non-commercial use only. Reading them yourself is what they are for. Before you publish the list to others at work, ask.

## What else could be called

Any other RSS feed: add its address to `FEEDS` in `feeders/sources/news.py` and its host to `HOSTS` in `feeders/web.py`.

## Traps

- A feed holds only the latest entries, so a large `days` does not reach far back.
- If one bank does not answer, the others are returned. You get an error only when all fail.
