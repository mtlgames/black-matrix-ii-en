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


def pack(items, shift=11):
    """Pack items (bytes/bytearray, or None/b'' for empty entries) into a .DAT archive."""
    if not items:
        raise ValueError('archive must have at least one entry')
    unit = 1 << shift
    hdr_len = 8 + 8 * len(items)
    at = (hdr_len + unit - 1) // unit
    tbl = bytearray()
    body = bytearray()
    for item in items:
        if not item:
            tbl += struct.pack('<II', at, 0)
            continue
        rem = len(item) % unit
        pad = (unit - rem) if rem else 0
        units = (len(item) + pad) // unit
        tbl += struct.pack('<II', at, units)
        body += item
        if pad:
            body += b'\0' * pad
        at += units
    hdr_pad = ((hdr_len + unit - 1) // unit) * unit - hdr_len
    return struct.pack('<HHI', len(items), 1, shift) + bytes(tbl) + (b'\0' * hdr_pad) + bytes(body)


def unpack(blob):
    """Recursively unpack a .DAT archive into (shift, items), or return blob if it is a leaf."""
    entries = parse(blob)
    if entries is None:
        return blob
    _, _, shift = struct.unpack_from('<HHI', blob)
    return shift, [unpack(blob[off:off + size]) if size else None for off, size in entries]


def build(tree):
    """Recursively pack a tree produced by unpack() back into bytes."""
    if isinstance(tree, tuple):
        shift, items = tree
        return pack([build(item) for item in items], shift)
    return tree


def repack(blob):
    """Recursively unpack and repack a .DAT archive."""
    return build(unpack(blob))


if __name__ == '__main__':
    with open(sys.argv[1], 'rb') as f:
        data = f.read()
    for p, leaf in walk(data):
        print('.'.join(map(str, p)), len(leaf), leaf[:12].hex(' '))
