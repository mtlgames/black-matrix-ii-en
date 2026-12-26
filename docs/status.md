# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Done: all phases pass. Release `release/Black_Matrix_II_EN_v1.0.zip` (patch + README, not in git), published 2026-12-26 as GitHub release v1.0 (D14) after a short human QA session with no reports. Build SHA-1 `271c2508da8eec777311897e96c5e29b8bdcab95`.
- **Done (phase 9):** `tools/release.py` (all gates, patch re-applied and compared, patchaudit). Agent playtest of chapters 1-5, battle and camp: every report line fixed or ruled in `docs/bugs.md`; three artwork fixes (save header dashes, battle-report ghost boxes, Formation plaque) re-checked by the tour and visual QA, not replayed by playtesters.
- **Done (phase 8):** every story text box, menu, message box, place name, battle card, ending screen and unit name seen in the emulator beside the original; visual-QA verdicts by the review agent (D8), false alarms ruled from enlarged crops with a reason each. Gate: `tools/qa_check.py`. How to re-run it: `docs/re/debug.md` §Whole-game tours.
  - Fixed on the way: dim and uneven button labels, unreadable save-screen line, weapon-school count running into the name, "Up15 Down15", staff-roll bracket gap, ailment marks, off-centre Stereo/Mono, "Slow" against the selected 1.
  - Any new build needs smoke, `tour.py` and `sweep.py` again (unchanged text blocks are skipped), then verdicts only for sheets whose pixels changed. The shots, sheets and verdicts live in `work/` (not in git).
  - Not covered: battle-end speech that depends on who is alive (its text is in the sweep); real memory-card swaps; a playthrough.
- **Done (phase 7):** `tools/check.py` = tests + `batches.py lint` + `lint_text.py`; `tests/test_insert.py` rebuilds the English disc and fails on any write outside text, font, artwork and `asm/text.asm` sites (stands in for `romdiff.py`: files grow).
- **Done (phase 6):** the whole script (`batches.py lint`: no shown Japanese line without English), 63 batch reviews and the story pass by the review agent (D8; every chapter's verdict comes from its report on the current text), all findings fixed or ruled (`docs/review-rulings.tsv`, `docs/polish.md`), every image of the graphics survey redrawn and put in by `tools/build.py` (`docs/re/graphics.md`). Gate: `tools/translated_check.py`.
  - The reports, pairs and story verdicts live in `work/` (not in git); a script edit makes a chapter's verdict stale: `batches.py chapters`, `qa_gate.py init`, `review.py --story NAME --force`, `qa_gate.py verdict` from the new report. Never write the verdict by hand; `translated_check.py` fails when the chapters differ from `script/`.
- **Done (phase 5):** Latin text engine, font, insertion, 38 measured boxes: `docs/re/font.md` §English text engine. Read that before touching `insert.py`.
- **Done (phase 4):** `script/` with tokenizer and round-trip tests: `docs/re/script.md`.
- **Done (phase 3):** byte-identical rebuild (`--text jp`): `docs/re/disc.md`.
- **Done (phase 2):** `tools/debug/`: cold-boot scenes, save editor, string viewer: `docs/re/debug.md`.
- **Done (phase 1):** recon in `docs/re/`.
- **Next:** player bug reports: GitHub issues. `tools/clean.py` was run after the release: `build/`, tour frames and most of `work/` must be rebuilt first.
- **Open bugs:** none (original game: 核 and 評 have no glyph, `docs/re/font.md`)
- **Waiting on the user:** nothing
