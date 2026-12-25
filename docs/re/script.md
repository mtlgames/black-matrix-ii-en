# PSI3 scripts, text encoding, pointers

## Text
- **verified** (`tests/test_recon.py`): Shift-JIS, byte order as usual (`82 a0` = あ), 2 bytes per character, ended by `00 00`. The draw path reads u16 and byte-swaps (0x1b0040).
- **verified** (handler 0x199f60): op `09 00 17 00` + text = one dialogue line; up to 4 lines queue per box. 41,492 lines in SCENARIO.DAT. `09 00 19 00` = menu choice (text, then a jump operand), 1a closes the menu (**guess**).
- Macros `①`..`⑧` (0x8740-0x8747) expand from 0x35e8b0 + n*32 (0x1b0040). `①` = hero name, `⑧` = a number (**guess** from context). `0xf040-0xf042` = private glyphs (table at gp-0x6ed0).
- No ASCII path: English needs full-width codes (2 bytes each) or a decoder change (phase 5).

## VM (disassembly, 0x19d620 - 0x19da10)
- u16 opcode. 8, 9, A take a second u16 as sub-op. Handler tables: op 8 0x2b28d0, op 9 0x2b26d0, op A 0x2b2510, others 0x2b29b0.
- Fetchers: u16 0x19d5a0; aligned u32 0x19d560 (skip to 4-byte boundary first); expression 0x19d5c0/0x19d620 (not read yet).

## Pointers
- **verified** by disassembly (0x19e300, a call): jump operand = u32 offset from file offset 0x10 (the code start), low bit cleared. Header: `PSI3`, u32 code size, u32 0, u32 0.
- Padding before u32 operands depends on position, so inserting text needs a full re-tokenize (as in `../black-matrix-en`, same VM family, different opcodes). Full opcode signatures: phase 4.

## Text outside the scripts (`tools/recon_text.py` -> `work/recon/textmap.tsv`)
- SYSTEM.DAT 4.0.0-4.0.4 item/skill names and descriptions; 4.1, 4.2 `test data kick00` tables.
- EXE: help strings ~0x1b5aa0, name-entry kana 0x1b73f0, save/load messages 0x1bda40 and 0x1bf448-0x1c1b62 (default name レイジ at 0x1bf448), level-up lines 0x1c2410-0x1c2dd0.
- Other hits (PCM, SOUND, BATTLE/12.1) are binary noise.
- Speaker names and place names are **pictures**: see `graphics.md`.
