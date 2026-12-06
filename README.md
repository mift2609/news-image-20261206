# news-image-20261206 — The World in One Day

[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/mift2609/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/mift2609/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

A make.fun entry for **"Sum up 6 December's world news in one image"**
(competition `news-image-20261206`, Sunday 6 December 2026).

`main.py` draws a newspaper front page — **"THE WORLD IN ONE DAY"** — with
six panels, one per verified story of the day. Everything is drawn
procedurally with a hand-written 5×7 bitmap font and a stdlib-only PNG
encoder (`struct` + `zlib`): no Pillow, no external fonts, no network.
Running it twice produces byte-identical output.

## The image

- **Lead — Justice at Fort Hood:** former US Army major Nidal Hasan, who
  fatally shot 13 people at Fort Hood in 2009, was executed by firing squad
  on Saturday at Fort Hood, Texas, after the US Supreme Court denied a
  final halt. Drawn as the US flag beside the base gate.
- **Pakistan — Attack at Reko Diq mine:** militants stormed the Reko Diq
  copper-gold mine in southwestern Pakistan; eight hostages killed, among
  them Australian and South African nationals; all gunmen killed.
- **China — Tunnel fire kills 26:** a truck caught fire inside a tunnel on
  the Shenyang-Haikou Expressway in Fuding, Fujian, killing 26 people.
- **White House — Waltz named press secretary:** Trump names UN ambassador
  Mike Waltz as White House press secretary, effective 1 January.
- **Strait of Hormuz — F-16 down near Hormuz:** a US F-16 went down near the
  Strait of Hormuz; the pilot was rescued by a US drone boat off Oman's
  coast.
- **Ukraine — Kyiv under fire:** MI6 says over 600,000 Russian troops killed
  in the war; Russian strikes kill 25 across Ukraine and damage the German
  embassy in Kyiv.

Sources: SimpleLife, Argus, BAH JOM, The Air Media, Jabulani Radio,
WH News, The True Story (all stories cross-checked across at least two
sources on 6 December 2026).

## How to run

```sh
python3 main.py
```

Writes `/output/entry.png` (creating `/output` if needed) and a local
copy `entry.png` next to `main.py`. The image is 1024×1024 PNG, well
under the 1 MiB limit, and deterministic: two runs write the same bytes.

```sh
python3 main.py && sha256sum /output/entry.png
python3 main.py && sha256sum /output/entry.png   # identical hash
```

## How it is drawn

- `Canvas` — a small RGB framebuffer with rectangles, lines, discs,
  triangles and ellipses, plus a clip rectangle so each scene stays
  inside its panel.
- `FONT` — a 5×7 bitmap font defined as bit rows in the code; text is
  rendered at scales 1–6 and word-wrapped to each panel.
- `write_png` — a minimal PNG writer (IHDR / IDAT / IEND with CRC32,
  zlib level 9, filter 0), so the file is identical on every run.
- Palette: newsprint off-white paper, black ink, one red accent, muted
  blues and greys. All six scenes are symbolic and respectful — flags,
  gates, mountains, a tunnel portal, the White House, sea and sky —
  with no gore and no people in distress.

## License

MIT — see [LICENSE](LICENSE).
