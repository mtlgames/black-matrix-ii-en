# Graphics text

`python -X utf8 tools/gfx.py [PREFIX]` draws the English images to `work/gfx/en/` (`sheet_*.png` = Japanese above English);
`tools/build.py` puts them in the disc (`gfx.apply`). Words and boxes: `gfx/labels.tsv`, `titles.tsv`, `places.tsv`; whole
atlases with moved pieces: `tools/gfx_atlas.py`. Fonts: `docs/fonts.md`.

## Formats
- **verified** RWI image (all decode, `tools/rwi.py OUT` -> sheets + index.tsv): `RWI `, u32 depth +0x10, colours +0x14,
  width +0x18, height +0x1c, cut count +0x20, palette offset +0x24 (RGBA), pixel offset +0x28, cut table offset +0x2c.
- **verified** cut table: u16 u, v, w, h per cut. Code draws `SprRegisterUnit(unit, cutIndex)` from the image's own table, so
  a wider English word needs only a bigger rectangle there.
- **verified** ANP layout (`tools/anp.py`, every file round-trips): frames of sprites [blend, x, y, ?, cut, ...] and its own
  cuts [u, v, w, h]. Image and layout go together: SYSTEM 24.x.n / n+1, BATTLE 6.0/6.10, 6.1 and 6.3 / 6.11, 6.12, 6.14,
  6.2/6.13, 6.4/6.15, 6.5/6.16, 6.6/6.17, 6.8/6.18, 6.20.n / n+1, 50.0/50.3.
- **verified** config menu: 30 u32 each in the EXE, x at 0x2b7650, y at 0x2b76d0, cut at 0x2b7750.
- **verified** the same image stored twice is replaced everywhere: `gfx.py` matches by content hash.

## Survey: text that was Japanese
Ids are `archive/dat-path`. `redrawn` rows are checked by `tests/test_gfx.py` against what the build replaces.

| Id | Content | State |
|---|---|---|
| SYSTEM/1.0 | memory card screen labels (cut 0 = a number's blank place, moved to 480,480: "or more" covers its old spot) | redrawn |
| SYSTEM/7.14, 7.16, 7.19, 7.20 | staff roll: company names in katakana (rest was English) | redrawn |
| SYSTEM/12.1 | Flight-Plan logo with small katakana reading | kept: a company logo |
| SYSTEM/14.3, 14.4, 14.5 | name-entry keys and buttons | redrawn |
| SYSTEM/15.2, 15.6 | world map: move prompt, yes/no, 15 place names | redrawn |
| SYSTEM/18.6 | seven weapon-school names | redrawn |
| SYSTEM/19.1 | total battle report labels | redrawn |
| SYSTEM/20.0 | game over: title screen / continue | redrawn |
| SYSTEM/21.0, 21.2 | config menu and its heading | redrawn |
| SYSTEM/23.0, 23.1, 23.2, 23.3 | memory card warning screens | redrawn |
| SYSTEM/24.1.0, 24.1.4, 24.1.6, 24.1.8, 24.1.10 | unit status labels, button help, plaques, ailment badges | redrawn |
| SYSTEM/24.1.2 | digits and Latin stat names only (first survey listed it by mistake) | kept: no Japanese |
| SYSTEM/24.3.0, 24.3.2, 24.3.4 | camp menu words (normal and greyed) | redrawn |
| SYSTEM/24.4.10 | unit list header | redrawn |
| SYSTEM/24.5.11, 24.5.12, 24.5.13, 24.5.14 | speaker name plates (32 names) | redrawn |
| BATTLE/6.0, 6.8, 6.20.0, 6.20.2, 6.20.4 | battle HUD: status words, camera help, command menus | redrawn |
| BATTLE/6.6 | status marks | redrawn |
| BATTLE/50.0, 50.5, 50.6, 50.7, 50.8, 50.9, 50.10 | battle card: chapter line, victory conditions (50.11-14 are copies) | redrawn |
| BATTLE/*.3 | battle titles, entries 51-116 | redrawn |
| EVENT/*.1 | location name plates, entries 3-116 | redrawn |

## Already English
Title, logos, NEW GAME / LOAD / CONFIG, difficulty, turn banners, "You did it!!", "RETRY!!", chapter CGs, staff roll.

## Surveyed in phase 8
- **verified** RenderWare textures (chunk 0x15, in dictionaries and models): `tools/rwtex.py OUT` puts all 1,328 different ones
  of SYSTEM.DAT and BATTLE.DAT on sheets. Characters, weapons, scenery, spell effects: Greek letters and invented runes, no
  Japanese. EVENT.DAT has none.
- `*.2` backdrops behind battle titles carry a decorative English-like line only.
- Every redrawn row above was seen in English in the emulator (`tools/debug/tour.py`), beside the original's screen.

## Widths found in the emulator
- Battle card conditions: 376 px of picture show (the frame covers the rest). World map place names: 206 px (the plate).
- Ailment badges: letters are thinner than the kanji, so they are drawn darker than the original's ink to stay readable.
- Plain labels (`gfx/labels.tsv`) take the bright part of the old ink for the same reason, and are centred without the tails
  of g and y, so words side by side share a line.

## Screens where wider words needed a code change (`asm/text.asm`)
- Weapon-school list (`statViewSkillWinCallBack`): the count and slash moved 10 px right, into the empty hundreds place, then
  the whole row with its icons 3 px more.
- Config: x of "Slow" (table 0x2b7650, one word per picture; y at 0x2b76d0, cut number at 0x2b7750) 313 -> 305.
