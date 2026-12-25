# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 3. Identity build is next; phases 0-2 are done. Last build: none yet.
- **Done (phase 2):** `tools/debug/`: 40 cold-boot scenes, game-written + edited save, string viewer. `check.py` 42/42 (~20 min). Notes: `docs/re/debug.md`.
- **Done:** Phase 0: repo wired, tools fetched (list in `AGENTS.md`), `tools/routes/boot.txt` goes from cold boot to name entry. Phase 1: recon in `docs/re/` (archives, script VM, encoding, font, graphics-text list), checked by `tests/test_recon.py`. No earlier English patch found (one web search).
- **Next:** Phase 3: `tools/build.py` unpacking and repacking with `mkpsxiso` to a byte-identical BIN, as a test.
  - Later phases: opcode signatures for extraction (phase 4); VWF, as text is 2 bytes per full-width cell (phase 5); texture dictionaries not surveyed (`docs/re/graphics.md`).
  - Debug-tool gaps for phase 8: viewer covers the dialogue box only (no narration/caption/menus); no warp yet for game over, battle report, staff roll, level-up; save editor edits name/raw bytes only (money etc. offsets unknown).
- **Open bugs:** none (original game: 核 and 評 have no glyph, `docs/re/font.md`)
- **Waiting on the user:** nothing
