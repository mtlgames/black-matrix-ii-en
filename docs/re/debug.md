# Debug tool: warps, string viewer, save editor

## Engine facts
- **verified**: the ELF keeps its symbol table (13k names): `tools/elfsym.py`, `tools/func.py NAME` disassembles with names.
- **verified**: `SceLst` names every SCENARIO.DAT entry (START, WMAP, AS20X.., A01AX.., F01AX..); `tools/debug/strings.py`.
- **verified** (by warping): script switches go through `PsiChange` (op 0x10); its load `CdReadDat(3, a1)` at 0x19e264 takes
  the entry number. main() loads entry 0 (title) the same way.
- **verified**: a script loaded cold, without its predecessor's setup, can wait forever on a background or portrait (script
  29 jumped to from New Game). Replacing the switch to script 29 (after AS20X) works for almost everything.
- **verified**: hub scripts AS25X-AS90X print `ERROR! 戦闘数0` when entered this way (they pick by battle count): not scenes.
  A03AX, C01AX, E01AX showed no text in 2500 frames; other prior state probably (**guess**).
- **verified**: BB01X/CB01X/DB01X/EB01X and BR00X-ER00X open the camp menu; AB01X is a battle.
- The `load` scene has an unformatted card, so it shows the no-card message; the real Load screen is the save cases.
- Dialogue: `EsmMes` stores each line's pointer in `EsmMesBuff[EsmMesBuffIndex]` (a0 at 0x199fa0).
- Save (**verified**, the game's own card): see `tools/debug/save.py`'s header. Checksum word sums cover only the first
  half of the data (the game's loop count); the card pages need ECC.

## Use
- Scene list: `tools/debug/scenes.tsv` + `SCENES` in `tools/debug/warp.lua`. Any script: `SCENE='script:<id>'`.
- All scenes plus edited saves: `python -X utf8 tools/debug/check.py` -> `work/states/*.p2s` and `.png`.
- String viewer: `tools/debug/viewer.lua` header. Dialogue box only.
- A cold-boot warp takes about 3,400 frames (title, NEW GAME, the prologue mashed through).

## Not covered yet
Narration/caption boxes in the viewer; shop buy/sell detail, level-up, game over, total battle report, staff roll scenes.

## Fast tours (phase 5)
- `tools/debug/warm.py IMAGE.cue OUTDIR SCENE...`: one shared boot, then all warps at once from its state; `OUTDIR/<scene>/final.png` and `scene.p2s`. The states are for that build only. Title-menu scenes (`config`, `load`, `title`) need the cold boot: use `camp_config`, `camp_load`.
- `tools/debug/walk.py IMAGE.cue OUTDIR "NAME=STATE.p2s: circle down ..."`: presses from such a state, a shot after each, one sheet per walk.
- `tools/debug/poke.lua` (`walk.py --script ... --var`): blood counter, battle questions/reports, spell range lines, without a playthrough. Blood = 0x2f5d18 (`PsiRegister`+8).
- Other projects' emulators share the 8 `emu.py` slots: a run can wait in the queue for minutes.
