# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 8. QA in the emulator is next; phases 0-7 are done. Last build: `build/black_matrix_ii_en.bin` + `.cue`, all text and artwork in English (SHA-1 `93d7322d9eb8a5bae7a647dd60f4272f0fac14fd`, after the phase 7 review fixes), `emu.py --smoke` ok.
- **Done (phase 6):** the whole script (`batches.py lint`: no shown Japanese line without English), 63 batch reviews and the story pass by the review agent (D8; every chapter's verdict comes from its report on the current text), all findings fixed or ruled (`docs/review-rulings.tsv`, `docs/polish.md`), every image of the graphics survey redrawn and put in by `tools/build.py` (`docs/re/graphics.md`). Gate: `tools/translated_check.py`.
  - The reports, pairs and story verdicts live in `work/` (not in git); a script edit makes a chapter's verdict stale: `batches.py chapters`, `qa_gate.py init`, `review.py --story NAME --force`, `qa_gate.py verdict` from the new report. Never write the verdict by hand; `translated_check.py` fails when the chapters differ from `script/`.
  - Seen in the emulator on this phase's builds: camp menu and its screens, shop, config, name entry, difficulty, battle card, battle HUD and menus, world map, dialogue and battle-talk boxes, card messages.
- **Done (phase 5):** Latin text engine, font, insertion, 38 measured boxes: `docs/re/font.md` §English text engine. Read that before touching `insert.py`.
- **Done (phase 4):** `script/` with tokenizer and round-trip tests: `docs/re/script.md`.
- **Done (phase 3):** byte-identical rebuild (`--text jp`): `docs/re/disc.md`.
- **Done (phase 2):** `tools/debug/`: cold-boot scenes, save editor, string viewer: `docs/re/debug.md`.
- **Done (phase 1):** recon in `docs/re/`.
- **Done (phase 7):** `tools/check.py` = tests + `batches.py lint` + `lint_text.py`; `tests/test_insert.py` rebuilds the English disc and fails on any write outside text, font, artwork and `asm/text.asm` sites (stands in for `romdiff.py`: files grow).
- **Next (phase 8):** smoke, warp tours of changed scenes, contact sheets, visual-QA verdicts (review agent), stress saves, `textcover.py`; set phase 8's `check`.
- **Look at in phase 8:** artwork not yet seen in-game: location plates, world-map prompt and place names, weapon-school names, total battle report, game over, staff roll, memory card warnings, the save screen's "Need ... KByte", level-up plaque, ailment badges, the battle questions. Config: "Slow" sits close to the selected 1. Texture dictionaries were never surveyed (`docs/re/graphics.md`). No warp yet for game over, staff roll and level-up (`tools/debug/poke.lua` shows the battle reports). Save-point names for a battle and clear data were not seen in-game. Speakers of s0384:03f08-04f22 have no label: check them in the scene.
- **Open bugs:** none (original game: 核 and 評 have no glyph, `docs/re/font.md`)
- **Waiting on the user:** nothing
