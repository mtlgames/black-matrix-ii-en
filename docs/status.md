# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check is next; phases 0-6 are done. Last build: `build/black_matrix_ii_en.bin` + `.cue`, all text and artwork in English (SHA-1 `2a93c4145bd3351d0744d1c4971dc910b504c5e8`), `emu.py --smoke` ok.
- **Done (phase 6):** the whole script (`batches.py lint`: no shown Japanese line without English), 63 batch reviews and two story passes by the review agent (D8), all findings fixed or ruled (`docs/review-rulings.tsv`, `docs/polish.md`), every image of the graphics survey redrawn and put in by `tools/build.py` (`docs/re/graphics.md`). Gate: `tools/translated_check.py`.
  - The reports, pairs and story verdicts live in `work/` (not in git); a script edit makes a chapter's verdict stale: `batches.py chapters`, `qa_gate.py init`, `review.py --story NAME --force`, verdict again.
  - Seen in the emulator on this phase's builds: camp menu and its screens, shop, config, name entry, difficulty, battle card, battle HUD and menus, world map, dialogue and battle-talk boxes, card messages.
- **Done (phase 5):** Latin text engine, font, insertion, 38 measured boxes: `docs/re/font.md` §English text engine. Read that before touching `insert.py`.
- **Done (phase 4):** `script/` with tokenizer and round-trip tests: `docs/re/script.md`.
- **Done (phase 3):** byte-identical rebuild (`--text jp`): `docs/re/disc.md`.
- **Done (phase 2):** `tools/debug/`: cold-boot scenes, save editor, string viewer: `docs/re/debug.md`.
- **Done (phase 1):** recon in `docs/re/`.
- **Next (phase 7):** put `batches.py lint`, `lint_text.py` and `romdiff.py` (writes outside allowed ranges) into the one-command check `tools/check.py`, set it as phase 7's `check`. Lint and widths already pass; `docs/polish.md` is fully ticked.
- **Look at in phase 8:** artwork not yet seen in-game: location plates, world-map prompt and place names, weapon-school names, total battle report, game over, staff roll, memory card warnings, level-up plaque, ailment badges, the battle questions. Config: "Slow" sits close to the selected 1. Texture dictionaries were never surveyed (`docs/re/graphics.md`). No warp yet for game over, staff roll and level-up (`tools/debug/poke.lua` shows the battle reports). Save-point names for a battle and clear data were not seen in-game. Speakers of s0384:03f08-04f22 have no label: check them in the scene.
- **Open bugs:** none (original game: 核 and 評 have no glyph, `docs/re/font.md`)
- **Waiting on the user:** nothing
