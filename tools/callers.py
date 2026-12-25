"""Who calls or takes the address of a function or global in the EXE.

`python -X utf8 tools/callers.py FontDecode MesWidth 0x1b0410`
Finds jal/j, lui+addiu/ori/load/store pairs (within 24 instructions), $gp-relative access and data words.
"""
import bisect
import struct
import sys

import disc
import elfsym

BASE, HEAD, TEXT_END, DATA_END = 0x100000, 0x80, 0x2b0000, 0x2c8000  # past DATA_END: debug tables


def refs(exe, gp):
    """Every reference in one pass: (target, address of the instruction or word, kind)."""
    words = struct.unpack_from(f'<{(DATA_END - BASE) // 4}I', exe, HEAD)
    ntext = (TEXT_END - BASE) // 4
    for i in range(ntext):
        w = words[i]
        op = w >> 26
        if op in (2, 3):
            yield (w & 0x3ffffff) << 2, BASE + 4 * i, 'jal' if op == 3 else 'j'
        elif op == 15:
            rt = w >> 16 & 31
            for j in range(i + 1, min(i + 25, ntext)):
                v = words[j]
                if v >> 26 >= 9 and v >> 26 != 15 and v >> 21 & 31 == rt:
                    s = v & 0xffff
                    yield ((w & 0xffff) << 16) + (s if v >> 26 == 13 else s - ((s & 0x8000) << 1)), BASE + 4 * j, 'addr'
                    break
        elif op >= 9 and w >> 21 & 31 == 28:
            s = w & 0xffff
            yield gp + s - ((s & 0x8000) << 1), BASE + 4 * i, 'gp'
    for i in range(ntext, len(words)):
        yield words[i], BASE + 4 * i, 'word'


def main(args):
    exe = disc.read('SLPS_201.87')
    syms = elfsym.symbols(exe)
    byname = {n: (a, z) for a, z, t, n in syms}
    funcs = sorted({a: n for a, z, t, n in syms if t == 2}.items())
    addrs = [a for a, _ in funcs]
    found = sorted(refs(exe, byname['_gp'][0]))
    for arg in args:
        lo, size = byname[arg] if arg in byname else (int(arg, 16), 4)
        print(f'== {arg} {lo:#x} size {size:#x}')
        for target, a, kind in found[bisect.bisect_left(found, (lo,)):bisect.bisect_left(found, (lo + max(size, 1),))]:
            i = bisect.bisect_right(addrs, a) - 1
            place = f'{funcs[i][1]}+{a - funcs[i][0]:#x}' if kind != 'word' else ''
            print(f'  {a:06x} {kind}{f"+{target - lo:#x}" if target != lo else ""} {place}')


if __name__ == '__main__':
    main(sys.argv[1:])
