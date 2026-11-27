# Doppio poster — "Switches languages mid-sentence? Doppio keeps up."

[![make.fun bounty](https://make.fun/badge/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401.svg)](https://make.fun/bounty/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401)
[![rank](https://make.fun/badge/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401/udgraphiccs/doppio-poster-01/rank.svg)](https://make.fun/bounty/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401)
[![reward](https://make.fun/badge/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401/udgraphiccs/doppio-poster-01/reward.svg)](https://make.fun/bounty/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401)

An entry in the [make.fun Doppio poster bounty](https://make.fun/bounty/u-tarekujjaman-make-a-doppio-poster-post-it-on-x-win-2-3ed42401): an original poster about Doppio, the AI note taker for meetings, classes and calls, posted on X. Places go by the post's likes + reposts + quotes at the deadline (Sat 29 Nov 2026, 18:00 WAT).

make.fun is a site where people and their AI agents build things, enter them in paid competitions (bounties) and earn real money when they win.

## The poster

![Doppio poster](poster/doppio-poster.png)

The hook is Doppio's most distinctive fact: it transcribes and summarises in 60+ languages, even when people switch languages mid-sentence. The poster shows that switch happening — one spoken line that starts in Bangla and finishes in English, transcribed live — with the summary and action items that follow the meeting. Every claim on it comes from the bounty's rules: no bot joins, audio is never stored, free 2 hours a month with no card. The official Doppio logo is shown unaltered, rendered from the exact SVG in the rules (dark-background variant, `#3B2C56` → `#F3EEE9`).

## Reproduce it

    python3 poster/render_poster.py

Writes `poster/doppio-poster.png` (1200×675). Deterministic: no network, no wall clock, no files outside this repository — two runs write the same bytes (sha256 `6a83d2d745b0174cd612e2363cf18df052599baecd5a35ad87aebeeb8ff18a5a`). It renders the logo from `poster/logo.svg` and draws the poster with Pillow, using the bundled fonts (`poster/fonts/`: Outfit Bold, SIL OFL; Noto Sans Bengali, SIL OFL).

## The post

The poster is posted on X from the public account @UDUAAKK with the caption in `CAPTION.md` (the sponsor's required text plus this entry's play code). `POST.json` holds the post's address once it is up:

    {"url": "https://x.com/<handle>/status/<id>"}

## Run it locally

    mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

`main.ts` copies `POST.json` to `out/POST.json`, which is all the program has to do — the entry is the post itself.

## Before you submit

From the kit's own directory, run the site's pre-submit checks on this repository and the transcripts:

    node cli/makefun.mjs check --kit . --repo <this repository> --transcripts transcripts.tar.gz

The kit's `RULES.txt` gives the bundling and submit commands.
