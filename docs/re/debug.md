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

## Whole-game tours (phase 8)
Both share one warm boot per build, run in parallel and stop with exit 1 when a run fails. `EMU_PS2_RENDERER=dx11` is about
2.8 times faster than software and looks the same; `EMU_SLOTS=14` takes slots of its own. Order for a new build:
1. `sweep.py`: every story text box (22,147, about 9,700 different ones) through the game's own box code, from script
   blobs put in RAM. Sheets `work/qa/tour/text/`, strings shown in `work/qa/cover/sweep/`, table `build/strings.tsv`. Blocks
   whose blobs did not change are skipped.
2. `tour.py`: every other screen, sheets `work/qa/tour/<group>_NN.png`; then `tour.py --jp`, the same pictures from the
   original disc in `work/qa/tour_jp/`. Groups: `plates` (place names), `cards` (battle cards), `endings` (boot, credits,
   report, world map, card warnings, level up, game over), `menus`, `pokes` (screens that need a rare state), `full` (menus of
   a full party: `stress.lua`), `messages` (every message box), `units` (all 162 unit names). `--only GROUP,GROUP`.
3. `qa_gate.py init`/`todo`, then `vqa.py` with `docs/visual-qa-brief.md`; `tools/qa_check.py` is the gate.

Parts they are made of, also useful alone:
- `force.py`: runs any PSI3 script ops from the warm state (`"over=0a/46"`); `sheets.py`: packs pictures on sheets.
- `walk.py --script tools/debug/poke.lua --var ...`: rare states without a playthrough; the variables are in its header.
- `card.lua` (battle card N with condition M), `mash.lua`, `messages.lua`, `names.lua`, `cover.lua` (logs `TEXT <address>`).

What a forced state gets wrong: story letterbox bars over the memory card warnings; a card's 3D model in its first frames.

## Not covered
Speech at a battle's end that depends on who is alive (its text is in the sweep). Scenery is checked on one map per battle.

## Human QA session
The skill's `humanqa.py` has no PS2 backend. Open the `.bin` in the PCSX2 GUI with `tools/emu-config/PCSX2.ini` and run `tools/debug/human_watch.py` beside it: Page Down files a shot and a savestate in `work/qa/human/NNN/`. Not yet tried with a real key press.

## Fast tours (phase 5)
- `tools/debug/warm.py IMAGE.cue OUTDIR SCENE...`: one shared boot, then all warps at once from its state; `OUTDIR/<scene>/final.png` and `scene.p2s`. The states are for that build only. Title-menu scenes (`config`, `load`, `title`) need the cold boot: use `camp_config`, `camp_load`.
- `tools/debug/walk.py IMAGE.cue OUTDIR "NAME=STATE.p2s: circle down ..."`: presses from such a state, a shot after each, one sheet per walk.
- `tools/debug/poke.lua` (`walk.py --script ... --var`): blood counter, battle questions/reports, spell range lines, without a playthrough. Blood = 0x2f5d18 (`PsiRegister`+8).
- Other projects' emulators share the 8 `emu.py` slots: a run can wait in the queue for minutes.
