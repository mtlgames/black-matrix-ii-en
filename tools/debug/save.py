"""Save editor for a PCSX2 memory card (.ps2: 512-byte pages + 16 spare bytes of ECC each).

    python -X utf8 tools/debug/save.py CARD.ps2                      list the game's save files
    python -X utf8 tools/debug/save.py CARD.ps2 OUT.ps2 --name TEXT  rename the hero (full-width, up to 6 chars)
    python -X utf8 tools/debug/save.py CARD.ps2 OUT.ps2 --set OFF=HEX..   patch bytes of the save

Save file (0x9000 bytes, McardMakeSaveData 0x1aad00): 0x40 header, PsiRegister 0x800, PsiFlag 0x800,
PsiRoot 0x400, +0x1c40 ItemList 0x6004, +0x7c44 StatUnit 0x100c, checksum at 0x8fc0.
"""
import argparse
import struct
import sys
from pathlib import Path

PAGE, RAW, CLUSTER = 512, 528, 1024
SUM_AT, SAVE_SIZE = 0x8fc0, 0x9000
NAME = 'レイジ'


def parity(b):
    return bin(b).count('1') & 1


def ecc(chunk):
    """The card's 3-byte Hamming code for 128 bytes."""
    col, line0, line1 = 0x77, 0x7f, 0x7f
    for i, b in enumerate(chunk):
        for bit, mask in enumerate((0x55, 0x33, 0x0f, 0, 0xaa, 0xcc, 0xf0)):
            col ^= parity(b & mask) << bit
        if parity(b):
            line0 ^= ~i
            line1 ^= i
    return bytes((col, line0 & 0x7f, line1 & 0x7f))


def checksum(data):
    """mcardMakeCheckSum (0x1aa8d0): seven u64 sums and a zero. The word sums cover only the first len/8 words."""
    words = struct.unpack_from(f'<{len(data) // 8}I', data)
    c = [sum(words), sum(w for w in words if w < 0x100), sum(w for w in words if 0x100 <= w < 0x200),
         data.count(0), data.count(1)]
    total = sum(c)
    return struct.pack('<8Q', *c, total, total, 0)


class Card:
    def __init__(self, raw):
        self.raw = bytearray(raw)
        sb = self.page(0) + self.page(1)
        if not sb.startswith(b'Sony PS2 Memory Card Format '):
            raise ValueError('not a formatted PS2 memory card')
        self.alloc, self.root = struct.unpack_from('<I4xI', sb, 0x34)
        self.ifc = struct.unpack_from('<32I', sb, 0x50)

    def page(self, n):
        return bytes(self.raw[n * RAW:n * RAW + PAGE])

    def cluster(self, n):
        return self.page(2 * n) + self.page(2 * n + 1)

    def next(self, rel):
        """The FAT entry of a data cluster (relative numbers)."""
        indirect = self.ifc[rel // 0x10000]
        fat = struct.unpack_from('<I', self.cluster(indirect), 4 * (rel // 256 % 256))[0]
        return struct.unpack_from('<I', self.cluster(fat), 4 * (rel % 256))[0]

    def chain(self, rel):
        while rel != 0x7fffffff:
            yield self.alloc + rel
            entry = self.next(rel)
            rel = entry & 0x7fffffff

    def entries(self, rel, count):
        blob = b''.join(self.cluster(c) for c in self.chain(rel))
        for i in range(count):
            e = blob[i * 512:i * 512 + 512]
            mode, length, at = struct.unpack_from('<H2xI8xI', e)
            yield mode, length, at, e[0x40:0x60].split(b'\0')[0].decode('ascii', 'replace')

    def saves(self):
        """{path: (first cluster, length)} of every 0x9000-byte file."""
        root = self.cluster(self.alloc + self.root)
        out = {}
        for mode, length, at, name in self.entries(self.root, struct.unpack_from('<I', root, 4)[0]):
            if mode & 0x20 and name not in ('.', '..'):
                for m, size, first, leaf in self.entries(at, length):
                    if m & 0x10 and size == SAVE_SIZE:
                        out[f'{name}/{leaf}'] = (first, size)
        return out

    def read(self, first, size):
        return b''.join(self.cluster(c) for c in self.chain(first))[:size]

    def write(self, first, data):
        pages = [p for c in self.chain(first) for p in (2 * c, 2 * c + 1)]
        for i, n in enumerate(pages[:len(data) // PAGE]):
            chunk = data[i * PAGE:(i + 1) * PAGE]
            spare = b''.join(ecc(chunk[j:j + 128]) for j in range(0, PAGE, 128))
            self.raw[n * RAW:n * RAW + RAW] = chunk + spare + bytes(4)


def edit(card, name=None, patches=()):
    saves = card.saves()
    if not saves:
        raise ValueError('no save file on the card')
    for first, size in saves.values():
        data = bytearray(card.read(first, size))
        if checksum(bytes(data[:SUM_AT])) != data[SUM_AT:]:
            raise ValueError('checksum does not match: not this game, or the layout is wrong')
        if name:
            old, new = NAME.encode('cp932'), name.encode('cp932')
            if len(new) > 12:
                raise ValueError('name is longer than 6 full-width characters')
            at = data.find(old)
            while at >= 0:
                data[at:at + 14] = new.ljust(14, b'\0')
                at = data.find(old, at + 14)
        for off, value in patches:
            data[off:off + len(value)] = value
        data[SUM_AT:] = checksum(bytes(data[:SUM_AT]))
        card.write(first, bytes(data))


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('card')
    ap.add_argument('out', nargs='?')
    ap.add_argument('--name')
    ap.add_argument('--set', action='append', default=[], metavar='OFF=HEX')
    a = ap.parse_args(argv)
    card = Card(Path(a.card).read_bytes())
    if not a.out:
        for path, (first, size) in card.saves().items():
            data = card.read(first, size)
            print(path, size, 'checksum ok' if checksum(data[:SUM_AT]) == data[SUM_AT:] else 'BAD CHECKSUM')
        return
    patches = [(int(o, 0), bytes.fromhex(v)) for o, v in (s.split('=') for s in a.set)]
    edit(card, a.name, patches)
    Path(a.out).write_bytes(card.raw)
    print('wrote', a.out)


if __name__ == '__main__':
    main(sys.argv[1:])
