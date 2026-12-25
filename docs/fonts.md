# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `fonts/PTSansNarrow-Bold.ttf` | https://github.com/google/fonts/tree/main/ofl/ptsansnarrow (2.003W) | SIL OFL 1.1 (`fonts/PTSansNarrow-OFL.txt`) | yes, as rendered pixels | all text the game draws from its font: `tools/make_font.py` -> `asm/latin.bin` | drawn at 23 px, 1 bit |
| `fonts/Cinzel-wght.ttf` | https://github.com/google/fonts/tree/main/ofl/cinzel | SIL OFL 1.1 (`fonts/Cinzel-OFL.txt`) | yes, as rendered pixels | battle titles, battle card, camp menu, plaques, game over (`tools/gfx.py`, `gfx_atlas.py`) | drawn with the game's colours and glow |
| `fonts/PlayfairDisplay-Italic-wght.ttf` | https://github.com/google/fonts/tree/main/ofl/playfairdisplay | SIL OFL 1.1 (`fonts/PlayfairDisplay-OFL.txt`) | yes, as rendered pixels | location name plates | same |
| `fonts/Tinos-Bold.ttf`, `Tinos-BoldItalic.ttf` | https://github.com/google/fonts/tree/main/ofl/tinos | SIL OFL 1.1 (`fonts/Tinos-OFL.txt`, from googlefonts/tinos) | yes, as rendered pixels | memory card screens, HUD words, map places | same |

PT Sans Narrow also draws the small labels (config, button help, name plates). The staff roll's company names are set from
letters of the game's own staff roll.

Not used: Liberation Sans Narrow (the prequels' font). Its licence file is the old Liberation licence (GPL 2 with an
embedding exception), not OFL.
