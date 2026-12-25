"""The .DAT archives: u16 count, u16 1, u32 shift, count x (u32 offset, u32 size) in (1 << shift)-byte units.

Nested containers use the same header with a smaller shift. `python -X utf8 tools/dat.py FILE.DAT` lists one.
"""
import struct
import sys


def parse(blob):
    """Entries as (byte offset, byte size), or None if blob is not a well-formed container."""
    if len(blob) < 16:
        return None
    count, one, shift = struct.unpack_from('<HHI', blob)
    if not count or one != 1 or shift > 11 or 8 + 8 * count > len(blob):
        return None
    unit = 1 << shift
    at = (8 + 8 * count + unit - 1) // unit
    out = []
    for i in range(count):
        off, size = struct.unpack_from('<II', blob, 8 + 8 * i)
        # entries are stored back to back; empty ones carry the running offset or zero
        if size:
            if off != at or (off + size) * unit > len(blob):
                return None
            at = off + size
        elif off not in (0, at):
            return None
        out.append((off * unit, size * unit))
    return out


def walk(blob, path=()):
    """Every leaf as (path, bytes), descending into nested containers."""
    entries = parse(blob)
    if entries is None:
        yield path, blob
        return
    for i, (off, size) in enumerate(entries):
        if size:
            yield from walk(blob[off:off + size], path + (i,))


if __name__ == '__main__':
    with open(sys.argv[1], 'rb') as f:
        data = f.read()
    for p, leaf in walk(data):
        print('.'.join(map(str, p)), len(leaf), leaf[:12].hex(' '))
