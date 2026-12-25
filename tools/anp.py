"""ANP sprite layouts (docs/re/graphics.md §ANP): the file beside an RWI atlas that says which rectangle is drawn where.

header 0x30: 'ANP ', version, date, 0, 0, u32 sequences, frames, cuts, then the offsets of the three blocks and the end.
Sequences and frames: u16 offsets from the block's start, one each. Frame: u16 count, then 16 bytes per sprite:
u16 blend and shade, s16 x, y (from the anchor the code gives), s16, u16 cut, 3 x u16 (0). Cut: u16 u, v, w, h.
"""
import struct

BLEND, X, Y, CUT = 0, 1, 2, 4  # fields of a sprite


def pad(b):
    return b + bytes(-len(b) % 16)


class Anp:
    def __init__(self, blob):
        assert blob[:4] == b'ANP '
        self.head = blob[:0x14]
        self.nseq, nframe, ncut, seq, frame, cut, end = struct.unpack_from('<7I', blob, 0x14)
        self.seq = blob[seq:frame]
        self.frames = []
        for o in struct.unpack_from(f'<{nframe}H', blob, frame):
            n, = struct.unpack_from('<H', blob, frame + o)
            self.frames.append([list(struct.unpack_from('<H3h4H', blob, frame + o + 2 + 16 * i)) for i in range(n)])
        self.cuts = [list(struct.unpack_from('<4H', blob, cut + 8 * i)) for i in range(ncut)]

    def build(self):
        offs, body, at = [], b'', 2 * len(self.frames)
        for f in self.frames:
            offs.append(at + len(body))
            body += struct.pack('<H', len(f)) + b''.join(struct.pack('<H3h4H', *s) for s in f)
        frames = pad(struct.pack(f'<{len(offs)}H', *offs) + body)
        cuts = b''.join(struct.pack('<4H', *c) for c in self.cuts)
        a = 0x30
        b = a + len(self.seq)
        c = b + len(frames)
        return pad(self.head + struct.pack('<7I', self.nseq, len(self.frames), len(self.cuts), a, b, c, c + len(cuts))
                   + self.seq + frames + cuts)
