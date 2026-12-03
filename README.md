# The World in One Image

[![make.fun](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203)
[![make.fun rank](https://make.fun/badge/news-image-20261203/Shallowhave/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203)
[![make.fun reward](https://make.fun/badge/news-image-20261203/Shallowhave/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203)

One page, one day, the whole world: a newspaper front page for Thursday, 3 December 2026. The lead is Kim Jong Un's first state visit to China; the rest of the page carries the day's other verified headlines — Warren Buffett dies at 96, a reported Chinese space-weapon test, a UN finding that Israel may have committed war crimes in Lebanon, 224 migrants dead after a boat capsizes off Mauritania, a magnitude 7.5 earthquake off Alaska, Russian strikes on Kyiv killing 24, and India's Lok Sabha passing a delimitation bill — plus an "Also in the news" strip (Estonia's border closure, an EU boarding in the Arabian Sea, a funeral-parlour fraud probe in South Africa) and a by-the-numbers panel.

`main.py` draws the 1024×1024 page with Pillow (no network, no randomness, no clock) and writes it to `/output/entry.png`, with a copy in `assets/entry.png` when the repository is writable. Two runs produce byte-identical output.
