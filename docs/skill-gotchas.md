# Skill gotchas

- emulator-qa.md §pcsx2-headless: `--script` Lua doesn't run in the repo folder; prefix relative data files with `ROOT`.
- emulator-qa.md §Debug tool: PS2 ELFs may keep their symbol table (this one does, 13k names); check before RE by disassembly.
- emulator-qa.md §Debug tool: `scene_states.py` passes no route, so warp.lua has to drive the pad itself (`pcsx2.set_input` in `L.on_frame`).
- platform-ps2.md: the R5900's sd/sq/daddu decode as ext/garbage under capstone MIPS64; read them with care.

- platform-ps2.md / setup.md: standalone PCSX2 v2.8.2 refuses a `.cue` ("Unable to identify the ISO image type"); open the `.bin`. `pcsx2-headless` takes the `.cue`.
- setup.md: `emu.py --selfcheck` at its default 900 frames fails on PS2 games with long logos (input not live yet); pass `--frames` at the title screen.
- setup.md: portable PCSX2 = empty `portable.ini` beside the exe plus `inis/PCSX2.ini` with `SetupWizardIncomplete = false`; the template `.gitignore` ignores `tools/emu-config/` until `!tools/emu-config/` is added.
- SKILL.md / assets AGENTS.md.template: the commands use `$SKILL`, which `doctor.py` fails until a `SKILL="$(python tools/skill.py)"` line is added.
- fonts / pipeline.md §Fonts: Liberation Sans Narrow 1.07.x is NOT OFL (GPL 2 + embedding exception, only Liberation 2.x is OFL and it has no Narrow). Several sister repos list it as OFL. Read the licence file, not the table you copy from.
- emulator-qa.md §pcsx2-headless: `emu.py` waits silently for one of 8 slots shared by every repo on the machine; a wrapper's `timeout` then kills runs that never started. Look at the process list before calling a run slow.
- pipeline.md §Marker: use text of odd and even length in every box; a one-letter last unit showed a renderer bug that full-width rulers hid.
- pipeline.md §Marker: grep for `memcpy` callers among the functions that use each string: strings glued from fixed-size pieces break with any new encoding.
- translation.md §Review: ask the reviewer for `EN: full corrected line` in every finding and collect them with a script (`tools/review.py --list / --fixes / --open`): 63 batches judged and fixed in one sitting, Minors included, so no polish backlog.
- translation.md §Review: a reviewer enforces the exact words of `style-reference.md` and `glossary.md`; two rows for one term, or a sample line that differs from the brief's fixed lines, come back as false findings.
- graphics.md §Edit and re-import: PS2 atlases here carry their own cut table (RWI +0x2c) and a layout file (ANP); widening a word is a data edit in both, no code patch.
- graphics.md §Lettering: `rectcover.py` takes a neighbour within its 4 px margin for the background and counts the empty columns before it as text (false "right 1"); print the alpha per column before widening a rect, waive with the reason.
- graphics.md §Edit and re-import: composite a redrawn image on a bright colour before judging it: a lost alpha looks right on black.
- pipeline.md §Checks: `batches.py` checks a glossary term per line; where the English wraps the term to the next string, move words so it stays on its own line.
- translation.md §Review: never write a story verdict by hand after a fix; a fresh re-review found two Important misreadings in a chapter that had only "Minor" edits.
- emulator-qa.md §sheet.py: `--changed` over 65 full-size frames takes over a minute in pure Python; pick frames by number instead.
- pipeline.md §Checks: `romdiff.py` cannot gate a disc whose files grow; unpack both discs and compare per file and archive entry (`tests/test_insert.py`).
- translation.md: the Write/Edit tools strip trailing spaces from a fix TSV; strings the code joins ("Chapter ") need the fix file written by a script.
