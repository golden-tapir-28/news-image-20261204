# THE WORLD — Friday 4 December 2026

[![make.fun](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/golden-tapir-28/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/golden-tapir-28/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204)

https://make.fun/bounty/news-image-20261204

A one-page newspaper front page for Friday 4 December 2026: 35 verified
stories from seven regions — North America, Latin America, Europe, the
Middle East, Africa, South Asia, and East Asia & Pacific — plus 11 items
in brief. The lead story is Bitcoin's crash to a two-year low after the US
warned that AI discoveries threaten today's encryption.

## How it works

`entry.png` (1024x1024) is rendered locally with Pillow by `render.py`,
from the verified stories collected for this edition. The render is
deterministic: running it twice produces byte-identical output.

`main.py` is stdlib-only (hashlib, os, shutil, struct, sys). It validates
`entry.png` — PNG magic bytes, IHDR chunk, 1024x1024 dimensions, IEND
trailer, at most 1 MiB — and then copies it to `$MAKEFUN_OUTPUT_DIR`
(default `/output`). It never renders anything at runtime and needs no
network, so it runs on the grader's stdlib-only Python 3.13 environment.
