# Reverse-engineering notes

One file per subsystem. Mark every finding with how far it is proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise.

| File | Covers | State |
|---|---|---|
| disc.md | archives, free space | verified (LBA independence guessed) |
| script.md | encoding, control codes, VM, pointers, non-script text | verified by test and disassembly; no in-game test yet |
| font.md | glyphs and code map | verified |
| graphics.md | image format and Japanese-art list | images verified; texture dictionaries unchecked |
| debug.md | warps, string viewer, save format | verified in the emulator |

No earlier English patch or public tools found locally; prequels' notes: `../black-matrix-en/docs/re/`.
