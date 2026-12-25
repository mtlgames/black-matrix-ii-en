"""Read files from the raw MODE2/2352 image (Form 1 data: 2048 bytes at offset 24 of each sector).

`python -X utf8 tools/disc.py` lists the root directory.
"""
import struct
from pathlib import Path

BIN = Path(__file__).resolve().parents[1] / 'rom' / 'Black-Matrix II (Japan).bin'


def sectors(f, lba, size):
    out = bytearray()
    f.seek(lba * 2352)
    for _ in range((size + 2047) // 2048):
        out += f.read(2352)[24:24 + 2048]
    return bytes(out[:size])


def listing(f):
    """{name: (lba, size)} of the root directory."""
    root = sectors(f, 16, 2048)[156:]
    data = sectors(f, *struct.unpack_from('<I4xI', root, 2))
    out, i = {}, 0
    while i < len(data):
        n = data[i]
        if not n:  # records never cross a sector: skip the padding
            i = (i // 2048 + 1) * 2048
            continue
        lba, size = struct.unpack_from('<I4xI', data, i + 2)
        name = data[i + 33:i + 33 + data[i + 32]].decode('ascii', 'replace')
        if not data[i + 25] & 2:
            out[name.split(';')[0]] = (lba, size)
        i += n
    return out


def read(name, path=BIN):
    with open(path, 'rb') as f:
        return sectors(f, *listing(f)[name])


if __name__ == '__main__':
    with open(BIN, 'rb') as disc:
        for name, (lba, size) in sorted(listing(disc).items(), key=lambda kv: kv[1]):
            print(f'{lba:8} {size:12} {name}')
