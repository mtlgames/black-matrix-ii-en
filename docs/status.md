# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build is next; phases 0-4 are done. Last build: `build/black_matrix_ii_en.bin` + `.cue` (identity, SHA-1 `51355e0e5309ed7ced934e570893400dbd42ee08`, `emu.py --smoke` ok).
- **Done (phase 4):** `tools/tbl.py` (copied from skill), `tools/make_tbl.py` -> `tbl/jp.tbl` (1,636 bijective chars + 3 control glyphs `{ext0}`..`{ext2}`), `tools/psi.py` (full verified PSI3 tokenizer & identity rebuilder for all 351 scripts, 0 bad targets out of 117,221 labels), `tools/extract.py` -> `script/` (347 JSON files, 47,489 strings: 341 unique `SCENARIO.DAT` scripts / 46,340 strings with `SceLst` names & `copies` deduplication, 5 `SYSTEM/4.0.*` tables / 823 strings, `SLPS_201.87` / 326 strings). `tests/test_extract.py` passes (`7 passed`). Notes updated in `docs/re/script.md` and `docs/re/font.md`.
- **Done (phase 3):** `tools/build.py` (checks `rom.sha1`, unpacks via `dumpsxiso`, repacks via `mkpsxiso` to byte-identical BIN), `tools/dat.py` (`pack`/`unpack`/`build`/`repack` roundtripping all 6 `.DAT` archives recursively), `tests/test_identity.py` passing (`2 passed`). Verified LBA independence by growing `DUMMY.DAT` +100 sectors and booting to Name Entry (`docs/re/disc.md`).
- **Done (phase 2):** `tools/debug/`: 40 cold-boot scenes, game-written + edited save, string viewer. `check.py` 42/42 (~20 min). Notes: `docs/re/debug.md`.
- **Done:** Phase 0: repo wired, tools fetched (list in `AGENTS.md`), `tools/routes/boot.txt` goes from cold boot to name entry. Phase 1: recon in `docs/re/` (archives, script VM, encoding, font, graphics-text list), checked by `tests/test_recon.py`. No earlier English patch found (one web search).
- **Next:** Phase 5: engine spike (VWF / ASCII / font) and marker build replacing every line with `[id] marker`, plus `boxes.py` width gate for every text group (`dialogue`, `choice`, `caption_name`, `caption`, `narration`, `char_base`, `char_rename`, item/skill/weapon/armor/accessory tables, EXE UI/help/menus/name entry).
  - Verify `0xf041` / `0xf042` (`{ext1}` / `{ext2}`) glyphs in-game during phase 5 (`ExtCode` at `gp-0x6ed0` points to glyph indices 366/367/368 = `‼`, `⁉`, `哀`, `docs/re/font.md`).
  - Later phases: texture dictionaries not surveyed (`docs/re/graphics.md`).
  - Debug-tool gaps for phase 8: viewer covers the dialogue box only (no narration/caption/menus); no warp yet for game over, battle report, staff roll, level-up; save editor edits name/raw bytes only (money etc. offsets unknown).
- **Open bugs:** none (original game: 核 and 評 have no glyph, `docs/re/font.md`)
- **Waiting on the user:** nothing
