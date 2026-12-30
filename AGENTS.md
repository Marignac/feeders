# Instructions for AI coding tools

**To use feeders in a project,** read [`feeders/AGENTS.md`](feeders/AGENTS.md). It is inside the package folder, so it comes along when somebody copies only that folder.

**To change feeders itself:**

- This repository is public. No keys, no private or company information, and no downloaded data, in files or in commit messages.
- Only the Python standard library. pandas and yfinance stay optional.
- Call a new series against the live source before you add it to `feeders/catalogue.csv`. Read the terms of a new source first, and record them in `feeders/catalogue.py`.
- Then run `python scripts/update_docs.py`, `python -m pytest`, `python -m ruff check .` and `python -m ruff format --check .`.
- Tests stay offline, with made-up figures.
