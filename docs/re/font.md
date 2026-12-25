# Font

- **verified** (rendered; `tests/test_recon.py`): SYSTEM.DAT entry 0, magic `BIT\0`, u32 0x2b740 at +0x18 = 1648 glyphs x 108 bytes, from +0x88. 27x27, 1bpp, 4 bytes per row, MSB left.
- Code -> glyph (decoder 0x1aff10; EXE vaddr = file offset + 0xfff80):
  - 0x8140-0x9872: u16 table 0x2b2ca0, index `(hi-0x81)*192 + lo-0x40`, value = glyph+1, 0 = none.
  - 0x989f-0xea9e: 25 codes at 0x2b4f90, indices+1 at 0x2b4fd0.
  - 0xf040-0xf042: table at gp-0x6ed0.
- 核 (0x8a6a) and 評 (0x955d) appear in scripts 366/384 but have no glyph (original bug).
- Full-width Latin, digits and punctuation exist. Fixed cell: an English build needs VWF (renderer 0x1b0290 / 0x1b0410, spike in phase 5).
