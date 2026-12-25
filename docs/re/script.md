# PSI3 scripts, text encoding, pointers

## Text
- **verified** (`tests/test_recon.py`, `tests/test_extract.py`): Shift-JIS, big-endian byte pairs (`82 a0` = あ), 2 bytes per character, ended by `00 00`. `fontExpandReplace` (0x1b0040) reads u16 and byte-swaps.
- **verified** (`tools/psi.py`, `tests/test_extract.py`): all 7 text-bearing opcodes in `SCENARIO.DAT`:
  - `09/17` (`EsmMes`): dialogue line (41,492 total across all 351 entries; up to 4 queue per box).
  - `09/19` (`EsmSel`): menu choice label + jump target `L` (1,232 total).
  - `09/58` (`EsmCaptionName`): caption speaker name (241 total).
  - `09/59` (`EsmCaptionMes`): caption line (794 total).
  - `09/64` (`EsmNarrationMes`): narration line (1,287 total).
  - `0a/14` (`SsmCharBase`): unit base name + 8 expressions (1,308 total).
  - `0a/62` (`SsmCharNameChange`): expression + character rename (1 total: `ランガー`).
- Macros `①`..`⑧` (0x8740-0x8747) expand from `FontReplace` (0x35e8b0 + n*32, 0x1b0040). `①` = hero name, `②` = item/skill/unit name in EXE messages, `⑧` = number from `PsiItoS`. `0xf040-0xf042` = private glyphs (`ExtCode` at `gp-0x6ed0` = 0x2c5b20), decoded as `{ext0}`..`{ext2}` in `tbl/jp.tbl`.
- No ASCII path: English needs full-width codes (2 bytes each) or a decoder change (phase 5).

## VM (disassembly, 0x19d620 - 0x19da10; verified across all 351 scripts)
- u16 opcode. `psiShiftExecMode` (0x19cf00) routes op 8 -> `BsmCodeFunc` (0x2b28d0), op 9 -> `EsmCodeFunc` (0x2b26d0), op A -> `SsmCodeFunc` (0x2b2510), others -> `PsiCodeFunc` (0x2b29b0).
- Fetchers: u16 `PsisysGetWordData` (0x19d5a0); 4-byte-aligned u32 `PsisysGetLongData` (0x19d560); RPN expression `PsisysEvaluate` (0x19d160, ended by u16 0: `1`=aligned u32, `2`=u16 reg, `3`=u16 flag, `0x80..0x91`=op).
- Complete opcode signatures: `tools/psi.py` (every handler checked against disassembly, 0 mismatches outside the 3 inline `PsiFunc*` handlers).
- `tests/test_extract.py`: 351/351 scripts tokenize with 0 bad targets (117,221 labels, all low bit 0), all-zero tails, and rebuild byte-identically via `psi.rebuild()`.

## Pointers
- **verified** (`tests/test_extract.py`): jump operand (`L` in `02`, `03`, `0e`, `09/19`, `0a/34`) = u32 offset from file offset `0x10` (code start), low bit 0.
- Header: `PSI3`, u32 **end offset from file start** (includes the 0x10 header), u32 0, u32 0. Files are zero-padded to 2048 bytes.
- Padding before u32 operands depends on position, so inserting text needs a full re-tokenize via `psi.rebuild()`.

## Extraction (`tools/extract.py` -> `script/`, `tbl/jp.tbl`)
- **verified** (`tests/test_extract.py`): 347 JSON files, 47,489 strings (deduplicated across 9 byte-identical duplicate scenario leaves via `copies`):
  - `script/scn/*.json`: 341 unique scripts with text, 46,340 strings. `name` comes from `SceLst` (u32 pointer table at 0x2ab600, 385 entries).
  - `script/table/*.json`: 5 `SYSTEM.DAT` tables (823 strings, all exact stride with zero leftover kana):
    - `weapon` (`SYSTEM/4.0.0`): head 0x10, stride 0x64, 224 rows (`name` +0x00/20, `desc1` +0x14/24, `desc2` +0x2c/24).
    - `armor` (`SYSTEM/4.0.1`): head 0x10, stride 0x64, 40 rows (same fields).
    - `accessory` (`SYSTEM/4.0.2`): head 0x10, stride 0x64, 24 rows (same fields).
    - `item` (`SYSTEM/4.0.3`): head 0x10, stride 0x78, 18 rows (`name` +0x00/20, `desc1` +0x14/24, `desc2` +0x2c/24, `desc3` +0x44/24).
    - `skill` (`SYSTEM/4.0.4`): head 0x10, stride 0x78, 54 rows (`name` +0x00/20, `desc1` +0x14/24, `desc2` +0x2c/24, `desc3` +0x44/24, `desc4` +0x5c/20).
  - `script/code/slps.json`: 326 `SLPS_201.87` strings in `0x2b5a00..0x2c3000` (save/load, status, camp, item, battle, cult, shop, level-up, config, help, weapon schools, default names including `レイジ`, `NameHiragana`/`NameKatakana`/`NameAlphameric` 9x10 grids, digit/symbol tables).
- `SYSTEM/4.1`, `4.2` are binary numeric tables. Other `textmap.tsv` hits (`PCM`, `SOUND`, `BATTLE/12.1`, `BATTLE/17.1`) are audio or RenderWare vertex data.
- Speaker names and place names are **pictures**: see `graphics.md`.
