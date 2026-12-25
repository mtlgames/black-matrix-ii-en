# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool is next; phases 0-1 are done. Last build: none yet.
- **Done:** Phase 0: repo wired, tools fetched (list in `AGENTS.md`), `tools/routes/boot.txt` goes from cold boot to name entry. Phase 1: recon in `docs/re/` (archives, script VM, encoding, font, graphics-text list), checked by `tests/test_recon.py`. No earlier English patch found (one web search).
- **Next:** Phase 2, a warp/debug tool: find how the game picks a `PSI3` script (SCENARIO.DAT entry) and event/battle, via the VM at 0x19d620 and the script-slot base 0x2f37f0 (see `docs/re/script.md`), with Lua in pcsx2-headless.
  - Later phases: opcode signatures for extraction (phase 4); VWF, as text is 2 bytes per full-width cell (phase 5); texture dictionaries not surveyed (`docs/re/graphics.md`).
- **Open bugs:** none (original game: 核 and 評 have no glyph, `docs/re/font.md`)
- **Waiting on the user:** nothing
