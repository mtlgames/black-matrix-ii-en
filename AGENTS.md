# Black/Matrix II (PS2 CD-ROM, SLPS-20187) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `<SKILL_DIR>/SKILL.md`; `$SKILL` = the directory holding its SKILL.md, printed by `python tools/skill.py`). Read it before ROM, text or QA work, plus its `references/platform-ps2.md`.

Fresh clone: `git config core.hooksPath tools/hooks`, then the `fetch_emu.py` targets under Paths.

## Commands (run from repo root, Bash; first set the skill path)
SKILL="$(python tools/skill.py)"
(or, in any shell, `python -X utf8 tools/sk.py <script>.py <args>` runs a skill script)

- Build:    `python -X utf8 tools/build.py`        -> build/black_matrix_ii_en.bin + .cue (checks the dump against `rom.sha1` first; `--text marker|ruler|torture|jp` = test builds, `tools/insert.py`)
- Check:    `python -X utf8 tools/check.py`  (all tests; the pre-commit hook runs this). Widths: `python -X utf8 tools/lint_text.py` (pixels per box, `docs/boxes.tsv`)
- Text and art: `python -X utf8 tools/translated_check.py` (phase 6 gate). Edit English only through `tools/batches.py fix FILE --since none`; reviews: `tools/review.py`; artwork: `tools/gfx.py` (`docs/re/graphics.md`)
- Look around: `tools/debug/warm.py` (many scenes at once), `walk.py` (button presses with shots), `poke.lua`: `docs/re/debug.md` §Fast tours. Marker build check: `python -X utf8 tools/debug/marker_check.py`
- Smoke:    `python -X utf8 $SKILL/scripts/emu.py build/black_matrix_ii_en.cue --out work/qa/smoke --route tools/routes/boot.txt --smoke` (before phase 3: the .cue in `rom/`)
- Warp:     `python -X utf8 $SKILL/scripts/emu.py <cue> --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='<name>'" --frames 12000` (names: `tools/debug/scenes.tsv`; never ask the user to play to a scene)
- Scenes:   `python -X utf8 tools/debug/check.py [--rom <cue>]` -> states + proof shots in `work/states/` (~20 min). String viewer and save editor: `docs/re/debug.md`.
- QA:       `python -X utf8 tools/qa_check.py` (phase 8 gate; needs `work/qa/` from `tools/debug/sweep.py`, `tour.py` and `vqa.py`: `docs/re/debug.md` §Whole-game tours)
- Release:  `python -X utf8 tools/release.py --version 1.0 --force` (all gates, patch, verify, zip in `release/`; never publish without the user)
- Clean:    `python -X utf8 tools/clean.py` (published projects: lists rebuildable/downloadable files; `--yes` deletes)

## Paths
- Original disc: `rom/Black-Matrix II (Japan).bin` + `.cue` (gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`).
- Tools, each `python -X utf8 $SKILL/scripts/fetch_emu.py <target>` (gitignored, `SOURCE.txt` in each folder has the URL): `pcsx2-headless` qa-1 (all QA), `ps2-bios`, `pcsx2` v2.8.2 (GUI, for playing), `mkpsxiso` v2.30, `armips` v0.11.0, `xdelta3` v3.1.0.
- GUI settings: copy `tools/emu-config/PCSX2.ini` to `tools/pcsx2/inis/` and create an empty `tools/pcsx2/portable.ini`. Open the `.bin` there (it refuses the `.cue`). Keys: arrows, Return = start, L = circle, K = cross, I = triangle, J = square.
- Savestates: `work/states/`. Proof shots: `work/qa/shots/`; `docs/screenshots/` holds only the 4 project-page images.
- Text: `script/`. Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.
- Prequels, same developer (Flight-Plan), PS1, our own translations: `../black-matrix-en` (Black/Matrix +), `../black-matrix-00` (Black/Matrix Zero). Reuse their glossary, archive and engine notes.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose. Independent reviews: `review_agent.py` with the agent in `docs/decisions.md`.
- The user's decisions: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Circle confirms, the title takes input from about frame 1650. emu.py `--mash-key circle`.

## Status
`docs/status.md`: done, next, open bugs. `docs/status.json`: each phase's check and whether it passed (rules inside); flip `passes` only after its check exits 0. Update both at the end of every session.
