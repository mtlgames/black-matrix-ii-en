"""rwtex.py OUT: every RenderWare PS2 texture of SYSTEM.DAT and BATTLE.DAT on contact sheets (the survey of docs/re/graphics.md).

Only the largest level, colours without alpha. 8-bit and 4-bit textures are stored swizzled when they are uploaded as 32-bit
pixels (width in the GIF packet = half the texture's).
"""
import re
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import disc  # noqa: E402


def unswizzle8(data, w, h):
    y, x = np.mgrid[0:h, 0:w]
    swap = ((y + 2) >> 2 & 1) * 4
    pos_y = ((y & ~3) >> 1) + (y & 1) & 7
    at = (y & ~15) * w + (x & ~15) * 2 + pos_y * w * 2 + ((x + swap) & 7) * 4 + ((y >> 1 & 1) + (x >> 2 & 2))
    # block row 16 texels high, 8 rows of 32-bit pixels
    return data[at % len(data)]


def rgb16(raw):
    c = np.frombuffer(raw, '<u2')
    return np.stack([(c >> s & 31) << 3 for s in (0, 5, 10)], -1).astype(np.uint8)


def palette(raw, count):
    colours = rgb16(raw) if len(raw) == count * 2 else np.frombuffer(raw, np.uint8).reshape(-1, 4)[:, :3]
    if count == 256:
        i = np.arange(256)
        colours = colours[(i & ~0x18) | (i & 8) << 1 | (i & 16) >> 1]
    return colours


def textures(blob):
    """(name, width, height, depth, picture or None) of each native texture."""
    for m in re.finditer(rb'\x15\0\0\0.{8}\x01\0\0\0\x08\0\0\0.{4}PS2\0', blob, re.S):
        at = m.start() + 12
        at += 12 + 8
        size, = struct.unpack_from('<I', blob, at + 4)
        name = blob[at + 12:at + 12 + size].split(b'\0')[0].decode('ascii', 'replace')
        at += 12 + size
        at += 12 + struct.unpack_from('<I', blob, at + 4)[0]  # mask name
        at += 12  # struct that holds the next two
        head = at + 12
        w, h, depth, flags = struct.unpack_from('<4I', blob, head)
        texels, colours = struct.unpack_from('<2I', blob, head + 48)
        data = head + 64 + 12
        picture = None
        gif = 0x50 if flags & 0x20000 else 0
        if depth in (4, 8) and colours:
            up_w = struct.unpack_from('<I', blob, data + 0x20)[0] if gif else w
            pixels = np.frombuffer(blob, np.uint8, w * h * depth // 8, data + gif)
            size = min(colours - gif, 4 << depth)  # 16 or 32 bits a colour; "colours" counts its GIF packet too
            pal = palette(blob[data + texels + gif:data + texels + gif + size], 1 << depth)
            if depth == 4:
                pixels = np.stack([pixels & 15, pixels >> 4], -1).reshape(-1)
            index = unswizzle8(pixels, w, h) if depth == 8 and up_w == w // 2 else pixels.reshape(h, w)
            picture = Image.fromarray(pal[index])
        elif depth == 16:
            picture = Image.fromarray(rgb16(blob[data + gif:data + gif + w * h * 2]).reshape(h, w, 3))
        elif depth == 32:
            picture = Image.fromarray(np.frombuffer(blob, np.uint8, w * h * 4, data + gif).reshape(h, w, 4)[:, :, :3])
        yield name, w, h, depth, picture


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    seen, cells, odd = set(), [], []
    for archive in ('SYSTEM.DAT', 'BATTLE.DAT'):
        for name, w, h, depth, picture in textures(disc.read(archive)):
            if picture is None:
                odd.append(f'{name} {w}x{h}x{depth}')
            elif (key := (w, h, picture.tobytes())) not in seen:
                seen.add(key)
                cells.append((f'{name} {w}x{h}', picture))
    for n in range(0, len(cells), 84):
        sheet = Image.new('RGB', (12 * 134, 7 * 146), (60, 0, 60))
        for i, (label, picture) in enumerate(cells[n:n + 84]):
            picture.thumbnail((132, 132))
            sheet.paste(picture, (i % 12 * 134, i // 12 * 146 + 12))
            ImageDraw.Draw(sheet).text((i % 12 * 134, i // 12 * 146), label, (255, 255, 0))
        sheet.save(out / f'tex_{n // 84:02d}.png')
    print(f'{len(cells)} different textures on {-(-len(cells) // 84)} sheets; not decoded: {odd}')


if __name__ == '__main__':
    main()
