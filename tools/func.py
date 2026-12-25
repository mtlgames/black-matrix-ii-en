"""Disassemble EE functions by symbol name or hex address, with call and data targets named.

`python -X utf8 tools/func.py gameMain PsiDebug` (needs `pip install capstone`)
"""
import bisect
import struct
import sys

from capstone import CS_ARCH_MIPS, CS_MODE_LITTLE_ENDIAN, CS_MODE_MIPS64, Cs

import disc
import elfsym

GP = 0x2d4d70  # replaced below from the _gp symbol


REG = ('zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 '
       's0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra').split()


def r5900(w):
    """The EE-only instructions capstone reads as something else: lq, sq and paddub (the compiler's register move)."""
    op, rs, rt, rd = w >> 26, REG[w >> 21 & 31], REG[w >> 16 & 31], REG[w >> 11 & 31]
    if op in (0x1e, 0x1f):
        imm = (w & 0xffff) - ((w & 0x8000) << 1)
        return f"{'lq' if op == 0x1e else 'sq':8} ${rt}, {imm:#x}(${rs})"
    if op == 0x1c and w & 0x7ff == 0x628:
        return f"{'move':8} ${rd}, ${rs}" if rt == 'zero' else f"{'paddub':8} ${rd}, ${rs}, ${rt}"
    return None


def main(args):
    exe = disc.read('SLPS_201.87')
    syms = elfsym.symbols(exe)
    byname = {n: (a, z) for a, z, t, n in syms}
    named = sorted({a: n for a, z, t, n in syms if a >= 0x100000 and not n.startswith('.')}.items())
    addrs = [a for a, _ in named]
    gp = byname.get('_gp', (GP, 0))[0]

    def name(a):
        i = bisect.bisect_right(addrs, a) - 1
        if i < 0 or a - addrs[i] > 0x4000:
            return ''
        return named[i][1] + (f'+{a - addrs[i]:#x}' if a != addrs[i] else '')

    md = Cs(CS_ARCH_MIPS, CS_MODE_MIPS64 | CS_MODE_LITTLE_ENDIAN)
    for arg in args:
        addr, size = byname[arg] if arg in byname else (int(arg, 16), 0x100)
        print(f'== {name(addr)} {addr:#x} size {size:#x}')
        hi = {}
        for off in range(0, size or 0x100, 4):
            a = addr + off
            word = exe[a - 0x100000 + 0x80:][:4]
            ee = r5900(struct.unpack('<I', word)[0])
            if ee:
                print(f'{a:06x} {ee}')
                continue
            ins = next(md.disasm(word, a), None)
            if not ins:
                print(f'{a:06x} .word {struct.unpack("<I", word)[0]:08x}')
                continue
            ops, note = ins.op_str, ''
            parts = [p.strip() for p in ops.split(',')]
            if ins.mnemonic in ('jal', 'j'):
                note = name(int(ops, 0))
            elif ins.mnemonic == 'lui':
                hi[parts[0]] = int(parts[1], 0) << 16
            elif '$gp' in ops:
                if '(' in ops:
                    imm = ops.split(',')[1].split('(')[0].strip()
                else:
                    imm = parts[-1]
                note = name(gp + int(imm or '0', 0))
            elif '(' in ops:
                imm, reg = parts[-1].rstrip(')').split('(')
                if reg in hi:
                    note = name(hi[reg] + int(imm or '0', 0))
            elif ins.mnemonic in ('addiu', 'ori') and len(parts) == 3 and parts[1] in hi:
                v = hi[parts[1]]
                note = name(v + int(parts[2], 0) if ins.mnemonic == 'addiu' else v | int(parts[2], 0))
            print(f'{a:06x} {ins.mnemonic:8} {ops}' + (f'   ; {note}' if note else ''))


if __name__ == '__main__':
    main(sys.argv[1:])
