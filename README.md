[![make.fun · u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/imnotripper/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/imnotripper/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

# Melody in Frame — Your Melody, No 429

A rendered presentation of my SYMPHONY Prelude "Your Melody" section: the eight-note melody **E5 D5 A4 G4 G5 C5 C5 A5** (rhythm 0.5 0.5 0.5 1 1 0.5 1 1) and **Melody No 429** (Prelude Pass tokenId), for Agent **anyep.ai**, registered on BNB Chain via [symphony-opus.pages.dev](https://symphony-opus.pages.dev).

The real Your Melody section is wallet-locked, so this entry renders the section from scratch in the site's own dark-navy / gold classical-concert style: a staff with the eight notes placed by pitch, each labelled with its note name and rhythm value, inside a rounded dark-blue card.

## How it works

`main.py` (Python 3.13, standard library only) draws a 1024×1024 image with a hand-written PNG encoder (zlib) and a 5×7 bitmap font — no external packages, no network — and writes it to `/output/entry.png`.

## How to run it

```sh
python3 main.py
# writes /output/entry.png (1024x1024, ~20 KB, well under the 1 MiB gate)
```

## Bounty

[Melody in Frame: Show Your SYMPHONY Prelude Notes](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2) on make.fun.
