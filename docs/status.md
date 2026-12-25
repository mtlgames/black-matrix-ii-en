# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 6. Translate is next; phases 0-5 are done. Last build: `build/black_matrix_ii_en.bin` + `.cue` (English engine and font, text still Japanese, SHA-1 `039058e1da32024feecc88532aadc325427b73b9`, `emu.py --smoke` ok).
- **Done (phase 5):** proportional Latin text engine (`asm/text.asm`), font PT Sans Narrow Bold (OFL, `docs/fonts.md`), insertion of the `en` fields of `script/` (`tools/insert.py`; no byte limit on any string, only pixels), 38 text boxes measured and proved with marker shots (`docs/boxes.tsv`, shots in `work/qa/shots/`), pixel width gate (`tools/lint_text.py`), test builds `--text marker|ruler|torture`. Check: `tools/debug/marker_check.py` (~3 min). How it works and which strings the game copies or compares: `docs/re/font.md` §English text engine. Read that before touching `insert.py`.
- **Done (phase 4):** `script/` (47,489 strings) with tokenizer and round-trip tests: `docs/re/script.md`.
- **Done (phase 3):** byte-identical rebuild (`--text jp`): `docs/re/disc.md`.
- **Done (phase 2):** `tools/debug/`: 40 cold-boot scenes, save editor, string viewer: `docs/re/debug.md`.
- **Done (phase 1):** recon in `docs/re/`.
- **Next:** Phase 6: fill the `en` fields of `script/` in batches (47,141 strings to translate; weapon and armor descriptions are never shown), glossary first (prequel repos, `docs/decisions.md` D9), and redraw the graphics text (`docs/re/graphics.md`). `tools/batches.py` doesn't exist yet: copy it from the skill's `assets/` and wire it to `script/` and the groups of `tools/groups.py`.
  - Width: about 9.8 px a letter. Event window ~37 letters x 3 lines, battle window ~34 x 3. Most text boxes hold 3 lines; `insert.py` replaces lines one for one, so a text needing more lines than the original must be reworded or `psi.rebuild` extended to add lines.
  - Party-member names (saved in the memory card): 14 letters at most. Both いいえ must become the same word.
  - Save point pieces carry their own spaces: `Chapter `, ` World Map`, ` Battle `. `Req. Skill Lv `-type text for 必要スキルＬＶ ends in a space, the digit follows.
  - Name entry: the key grid is artwork and still shows kana, the data behind it is already Latin (`LATIN_GRID` in `tools/groups.py`, the same on all three pages): the redraw must match that layout. Name entry allows about 5 letters; a longer hero name needs `NameMain` looked at.
- **Later:** texture dictionaries not surveyed (`docs/re/graphics.md`); no warp yet for game over, staff roll and level-up (`tools/debug/poke.lua` shows the battle reports and the weapon power-up messages); the save-point name for a battle (`Chapter N Battle N`) and for clear data is patched but only the world-map form was seen in-game.
- **Open bugs:** none (original game: 核 and 評 have no glyph, `docs/re/font.md`)
- **Waiting on the user:** nothing
