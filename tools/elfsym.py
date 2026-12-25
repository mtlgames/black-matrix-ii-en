"""The ELF's symbol table (names of functions and globals) -> work/recon/symbols.tsv: addr, size, type, name."""
import struct
from pathlib import Path

import disc

ROOT = Path(__file__).resolve().parents[1]


def symbols(d):
    shoff = struct.unpack_from('<I', d, 32)[0]
    esz, n, _ = struct.unpack_from('<HHH', d, 46)
    secs = [struct.unpack_from('<10I', d, shoff + i * esz) for i in range(n)]
    out = []
    for s in secs:
        if s[1] != 2:  # SHT_SYMTAB
            continue
        strs = secs[s[6]][4]
        for i in range(s[5] // 16):
            name, val, size, info = struct.unpack_from('<IIIB', d, s[4] + 16 * i)
            if name:
                label = d[strs + name:d.index(b'\0', strs + name)].decode('latin1')
                out.append((val, size, info & 15, label))
    return sorted(out)


if __name__ == '__main__':
    syms = symbols(disc.read('SLPS_201.87'))
    (ROOT / 'work/recon').mkdir(parents=True, exist_ok=True)
    (ROOT / 'work/recon/symbols.tsv').write_text(''.join(f'{v:08x}\t{z}\t{t}\t{n}\n' for v, z, t, n in syms), 'utf-8')
    print(len(syms), 'symbols')
