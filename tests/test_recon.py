"""Phase 1 claims in docs/re/, checked against the disc."""
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT / 'tools'))

import check_rom  # noqa: E402
import dat  # noqa: E402
import disc  # noqa: E402

EXE_BASE = 0xfff80          # RAM address of file offset 0 of SLPS_201.87
GLYPHS = 1648               # SYSTEM.DAT entry 0, 27x27 1bpp from +0x88
TEXT_OP = b'\x09\x00\x17\x00'


def test_dump():
    check_rom.check()


def test_archives_chain():
    for name in ('SCENARIO', 'SYSTEM', 'BATTLE', 'EVENT', 'SOUND', 'PCM'):
        assert dat.parse(disc.read(f'{name}.DAT')), name


def glyph_codes():
    """Codes the EXE's decoder (0x1aff10) can draw -> glyph index."""
    exe = disc.read('SLPS_201.87')

    def u16(addr):
        return struct.unpack_from('<H', exe, addr - EXE_BASE)[0]

    codes = {}
    for code in range(0x8140, 0x9873):
        hi, lo = code >> 8, (code & 0xff) - 0x40
        value = u16(0x2b2ca0 + 2 * ((hi - 0x81) * 192 + lo)) if lo >= 0 else 0
        if value:
            codes[code] = value - 1
    for i in range(25):
        codes[u16(0x2b4f90 + 2 * i)] = u16(0x2b4fd0 + 2 * i) - 1
    codes.update({code: None for code in range(0xf040, 0xf043)})  # small table at gp-0x6ed0
    return codes


def test_font_and_script_encoding():
    font = disc.read('SYSTEM.DAT')
    assert font[0x800:0x804] == b'BIT\0'
    assert struct.unpack_from('<I', font, 0x800 + 0x18)[0] == GLYPHS * 108
    codes = glyph_codes()
    assert all(i is None or 0 <= i < GLYPHS for i in codes.values())
    macros = range(0x8740, 0x8748)  # expanded from RAM before the glyph lookup
    lines, missing = 0, set()
    for _, leaf in dat.walk(disc.read('SCENARIO.DAT')):
        assert leaf[:4] == b'PSI3'
        at = leaf.find(TEXT_OP)
        while at >= 0:
            if at % 2 == 0:
                lines, i = lines + 1, at + 4
                while leaf[i:i + 2] != b'\0\0':
                    code = int.from_bytes(leaf[i:i + 2], 'big')
                    if code not in codes and code not in macros:
                        missing.add(hex(code))
                    i += 2
            at = leaf.find(TEXT_OP, at + 2)
    assert lines > 40000
    assert missing == {'0x8a6a', '0x955d'}, missing  # 核, 評: no glyph in the original font either
