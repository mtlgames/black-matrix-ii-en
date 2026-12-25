# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `fonts/PTSansNarrow-Bold.ttf` | https://github.com/google/fonts/tree/main/ofl/ptsansnarrow (2.003W) | SIL OFL 1.1 (`fonts/PTSansNarrow-OFL.txt`) | yes, as rendered pixels | all text the game draws from its font: `tools/make_font.py` -> `asm/latin.bin` | drawn at 23 px, 1 bit |

Not used: Liberation Sans Narrow (the prequels' font). Its licence file is the old Liberation licence (GPL 2 with an
embedding exception), not OFL.
