# Skill gotchas

- platform-ps2.md / setup.md: standalone PCSX2 v2.8.2 refuses a `.cue` ("Unable to identify the ISO image type"); open the `.bin`. `pcsx2-headless` takes the `.cue`.
- setup.md: `emu.py --selfcheck` at its default 900 frames fails on PS2 games with long logos (input not live yet); pass `--frames` at the title screen.
- setup.md: portable PCSX2 = empty `portable.ini` beside the exe plus `inis/PCSX2.ini` with `SetupWizardIncomplete = false`; the template `.gitignore` ignores `tools/emu-config/` until `!tools/emu-config/` is added.
- SKILL.md / assets AGENTS.md.template: the commands use `$SKILL`, which `doctor.py` fails until a `SKILL="$(python tools/skill.py)"` line is added.
