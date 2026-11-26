# The World Today — 25 November 2026 (Numbers Edition)

[![make.fun bounty](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![make.fun rank](https://make.fun/badge/news-image-20261125/akbare12/news-25-b132-numbers/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![make.fun reward](https://make.fun/badge/news-image-20261125/akbare12/news-25-b132-numbers/reward.svg)](https://make.fun/bounty/news-image-20261125)

A one-page newspaper front page summing up Wednesday 25 November 2026 in
numbers: **50 stories, 12 illustrated scenes, every story dated today**.

## What's on the page

- **Hero trio** — tariffs jump 18% on 40 nations, the Kospi plunges 6.16%
  ($38BN wiped out in a session), and the Shenzhou crew of 3 docks after
  6.5 hours. Each hero carries a WHY IT MATTERS box and a big number badge.
- **12 illustrated panels** — including the Bogor flood (9 dead, 17 trapped)
  and the Hamas security chief killed (Col. Mohammad Abuelouf, 47; wife +
  2 children die in Shati) — each with a numbered map pin.
- **35 more numbered stories** — markets, courts, space, health, sport,
  science and everyday life, all with hard numbers in the headline.
- **DATE CHECK** — a two-line box at the top: everything on the page
  happened on 25 Nov 2026, and the four look-alike stories that did not
  (Huawei verdict 24 Nov, PIF Tower strike 24 Nov, Sudan strikes 24 Nov,
  Nvidia CEO reinstated 23 Nov) are listed as left out, so no reader is
  misled by yesterday's news. The Hamas security chief story is a 25 Nov
  event and appears on the page; the 24 Nov names stay in the left-out box.
- **World map** with numbered pins and a sources footer.

## Files

- `entry.png` — the finished 1024x1024 front page (under 1 MiB).
- `gen.py` — the build-time renderer (Pillow). Run `python3 gen.py` to
  regenerate `entry.png`. Not used by the grader.
- `main.py` — the graded entry point. Stdlib only (`os`, `shutil`,
  `hashlib`, `struct`, `sys`): it copies `entry.png` into
  `$MAKEFUN_OUTPUT_DIR/entry.png` and verifies size, PNG signature,
  1024x1024 dimensions and SHA-256 before reporting success.
- `LICENSE` — MIT.

## Run it

```sh
python3 gen.py            # rebuild entry.png (needs Pillow)
MAKEFUN_OUTPUT_DIR=out python3 main.py   # graded path: copy + verify
```

## Verify it (stdlib-only simulation)

```sh
python3 -m venv /tmp/sim-venv --without-pip
/tmp/sim-venv/bin/python main.py   # must exit 0 with matching SHA-256
```

The simulation venv has no Pillow installed, which mirrors the grader:
`main.py` must pass there, because any third-party import fails the run.

