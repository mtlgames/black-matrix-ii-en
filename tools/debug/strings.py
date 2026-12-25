"""Script strings for the string viewer. An id is <SCENARIO entry>:<hex offset of the text in the entry>.

`python -X utf8 tools/debug/strings.py OUT.txt 9 28:0x52 ...` writes "id hexbytes" lines (a bare entry number
takes all its strings), the LIST input of tools/debug/viewer.lua.
"""
import struct
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import dat  # noqa: E402
import disc  # noqa: E402
import elfsym  # noqa: E402

# dialogue line, menu choice, and the name-entry default (op 0x14 of the 0x0a table)
TEXT_OPS = (b'\x09\x00\x17\x00', b'\x09\x00\x19\x00', b'\x0a\x00\x14\x00')


def script_names():
    """SCENARIO entry number -> the game's own name (the SceLst pointer table)."""
    exe = disc.read('SLPS_201.87')
    addr, size = {n: (a, z) for a, z, _, n in elfsym.symbols(exe)}['SceLst']
    out = []
    for i in range(size // 4):
        p = struct.unpack_from('<I', exe, addr - 0xfff80 + 4 * i)[0] - 0xfff80
        out.append(exe[p:exe.index(b'\0', p)].decode('cp932'))
    return out


def entry(number):
    blob = disc.read('SCENARIO.DAT')
    off, size = dat.parse(blob)[number]
    return blob[off:off + size]


def raw_strings(data):
    """(offset, bytes without terminator) of every text operand, in file order."""
    i = 0x10
    while i + 4 <= len(data):
        if data[i:i + 4] in TEXT_OPS:
            start = end = i + 4
            while data[end:end + 2] not in (b'\0\0', b''):
                end += 2
            if end > start:
                yield start, data[start:end]
            i = end
        i += 2


def strings(number):
    for off, raw in raw_strings(entry(number)):
        yield off, raw.decode('cp932', 'replace')


def main(out, ids):
    lines = []
    for spec in ids:
        number, _, at = spec.partition(':')
        for off, raw in raw_strings(entry(int(number))):
            if not at or off == int(at, 16):
                lines.append(f'{number}:{off:#x} {raw.hex()}')
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text('\n'.join(lines) + '\n', 'ascii')
    print(len(lines), 'strings')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
