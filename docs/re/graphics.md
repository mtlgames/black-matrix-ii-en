# Graphics text survey

**verified** format (all images decode, `tools/rwi.py OUT` -> sheets + index.tsv): `RWI `, u32 depth at +0x10, colours +0x14, width +0x18, height +0x1c, palette offset +0x24 (RGBA), pixel offset +0x28. Ids below are `archive/dat-path`, as labelled on the sheets.

## Japanese, to redraw
| Id | Content |
|---|---|
| SYSTEM/1.0 | memory card screen labels (file count, card slot, free space, damaged file, version mismatch) |
| SYSTEM/7.14-7.20 | staff roll: company names in katakana (rest is English) |
| SYSTEM/12.1 | Flight-Plan logo with フライト・プラン (a logo: keep) |
| SYSTEM/14.3-14.5 | name-entry keys: kana grids and かな/カナ/英数/進む/戻る/消去/終了 buttons |
| SYSTEM/15.2, 15.6 | world map: move prompt, はい/いいえ, 15 place names |
| SYSTEM/18.6 | seven weapon-school names (速剣術 ...) |
| SYSTEM/19.1 | total battle report labels |
| SYSTEM/20.0 | game over: title screen / continue |
| SYSTEM/21.0, 21.2 | config menu and its button help |
| SYSTEM/23.0-23.3 | memory card warning screens (4 full paragraphs) |
| SYSTEM/24.1.0, 24.1.2, 24.1.4, 24.1.6, 24.1.8, 24.1.10 | unit status labels, button help, 編制 / レベルアップ, status-ailment icons |
| SYSTEM/24.3.0, 24.3.2, 24.3.4 | camp menu words (normal and greyed) |
| SYSTEM/24.4.10 | unit list header (切り替え) |
| SYSTEM/24.5.11-24.5.14 | speaker name plates (32 names) |
| BATTLE/6.0, 6.8, 6.20.0, 6.20.2, 6.20.4 | battle HUD: status words, camera help, command menus |
| BATTLE/6.6 | 眠 / 石 / 死 status marks |
| BATTLE/50.0, 50.5-50.10 | battle card: chapter line, victory conditions |
| BATTLE/51.3-116.3 (`*.3`) | battle titles (about 60 cards) |
| EVENT/N.1 (N = 3-116) | location name plates (about 50) |

## Already English
Title, logos, NEW GAME / LOAD / CONFIG, difficulty, turn banners, "You did it!!", "RETRY!!", chapter CGs, staff roll.

## Not checked (phase 8 must cover)
- RenderWare texture dictionaries (chunk 0x16: SYSTEM/9.3, 10.3, 11.3, 13.4, 15.0, 24.6.*, 24.7.*, BATTLE many) are not decoded; `0x10` clumps may embed textures. Look for Japanese on screen there.
- `*.2` backdrops behind battle titles carry a decorative English-like line only.
