# Skill gotchas

- emulator-qa.md §pcsx2-headless: `--script` Lua doesn't run in the repo folder; prefix relative data files with `ROOT`.
- emulator-qa.md §Debug tool: PS2 ELFs may keep their symbol table (this one does, 13k names); check before RE by disassembly.
- emulator-qa.md §Debug tool: `scene_states.py` passes no route, so warp.lua has to drive the pad itself (`pcsx2.set_input` in `L.on_frame`).
- platform-ps2.md: the R5900's sd/sq/daddu decode as ext/garbage under capstone MIPS64; read them with care.

- platform-ps2.md / setup.md: standalone PCSX2 v2.8.2 refuses a `.cue` ("Unable to identify the ISO image type"); open the `.bin`. `pcsx2-headless` takes the `.cue`.
- setup.md: `emu.py --selfcheck` at its default 900 frames fails on PS2 games with long logos (input not live yet); pass `--frames` at the title screen.
- setup.md: portable PCSX2 = empty `portable.ini` beside the exe plus `inis/PCSX2.ini` with `SetupWizardIncomplete = false`; the template `.gitignore` ignores `tools/emu-config/` until `!tools/emu-config/` is added.
- SKILL.md / assets AGENTS.md.template: the commands use `$SKILL`, which `doctor.py` fails until a `SKILL="$(python tools/skill.py)"` line is added.
