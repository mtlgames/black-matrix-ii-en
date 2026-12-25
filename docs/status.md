# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract is next; phases 0-3 are done. Last build: `build/black_matrix_ii_en.bin` + `.cue` (identity, SHA-1 `51355e0e5309ed7ced934e570893400dbd42ee08`, `emu.py --smoke` ok).
- **Done (phase 3):** `tools/build.py` (checks `rom.sha1`, unpacks via `dumpsxiso`, repacks via `mkpsxiso` to byte-identical BIN), `tools/dat.py` (`pack`/`unpack`/`build`/`repack` roundtripping all 6 `.DAT` archives recursively), `tests/test_identity.py` passing (`2 passed`). Verified LBA independence by growing `DUMMY.DAT` +100 sectors and booting to Name Entry (`docs/re/disc.md`).
- **Done (phase 2):** `tools/debug/`: 40 cold-boot scenes, game-written + edited save, string viewer. `check.py` 42/42 (~20 min). Notes: `docs/re/debug.md`.
- **Done:** Phase 0: repo wired, tools fetched (list in `AGENTS.md`), `tools/routes/boot.txt` goes from cold boot to name entry. Phase 1: recon in `docs/re/` (archives, script VM, encoding, font, graphics-text list), checked by `tests/test_recon.py`. No earlier English patch found (one web search).
- **Next:** Phase 4: extract text to repo format with roundtrip test (`encode(decode())` == original bytes) and full coverage of text ranges.
  - Later phases: opcode signatures for extraction (phase 4); VWF, as text is 2 bytes per full-width cell (phase 5); texture dictionaries not surveyed (`docs/re/graphics.md`).
  - Debug-tool gaps for phase 8: viewer covers the dialogue box only (no narration/caption/menus); no warp yet for game over, battle report, staff roll, level-up; save editor edits name/raw bytes only (money etc. offsets unknown).
- **Open bugs:** none (original game: 核 and 評 have no glyph, `docs/re/font.md`)
- **Waiting on the user:** nothing
