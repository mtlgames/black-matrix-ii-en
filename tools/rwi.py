"""RWI images: 'RWI ', ..., depth @0x10, colours @0x14, width @0x18, height @0x1c, palette offset @0x24, pixels @0x28.

`python -X utf8 tools/rwi.py OUT` writes every distinct image as PNG plus contact sheets and OUT/index.tsv.
"""
import hashlib
import io
import os
import struct
import sys

from PIL import Image, ImageDraw

import dat


def decode(blob):
    depth, colours, w, h = struct.unpack_from('<4I', blob, 0x10)
    pal_at, pix_at = struct.unpack_from('<2I', blob, 0x24)
    if depth == 32:
        return Image.frombytes('RGBA', (w, h), blob[pix_at:pix_at + w * h * 4])
    pal = blob[pal_at:pal_at + colours * 4]
    if depth == 8:
        pix = blob[pix_at:pix_at + w * h]
    elif depth == 4:
        # one byte per pixel on RenderWare PS2 images; packed nibbles if the data is half that size
        pix = blob[pix_at:pix_at + w * h]
        if len(pix) < w * h:
            pix = bytes(n for b in blob[pix_at:pix_at + w * h // 2] for n in (b & 15, b >> 4))
    else:
        raise ValueError(f'depth {depth}')
    img = Image.frombytes('P', (w, h), pix)
    img.putpalette(pal, 'RGBA')
    return img.convert('RGBA')


def images(files='work/iso/files', names=('SYSTEM', 'BATTLE', 'EVENT', 'SCENARIO')):
    seen = set()
    for name in names:
        with open(f'{files}/{name}.DAT', 'rb') as f:
            data = f.read()
        for path, leaf in dat.walk(data):
            if leaf[:4] != b'RWI ':
                continue
            key = hashlib.sha1(leaf).digest()
            if key not in seen:
                seen.add(key)
                yield name, '.'.join(map(str, path)), leaf


def sheets(out, cell=256, cols=5, rows=4):
    os.makedirs(out, exist_ok=True)
    pending, n, failed = {}, {}, []
    index = open(f'{out}/index.tsv', 'w', encoding='utf-8')

    def flush(name):
        tiles = pending.pop(name, [])
        if not tiles:
            return
        sheet = Image.new('RGB', (cols * cell, rows * (cell + 14)), (90, 0, 90))
        draw = ImageDraw.Draw(sheet)
        for i, (label, thumb) in enumerate(tiles):
            x, y = i % cols * cell, i // cols * (cell + 14)
            draw.text((x + 2, y + 1), label, fill=(255, 255, 0))
            sheet.paste(thumb, (x, y + 14), thumb)
        n[name] = n.get(name, 0) + 1
        sheet.save(f'{out}/{name}_{n[name]:03}.png')

    for name, path, leaf in images():
        try:
            img = decode(leaf)
        except (ValueError, struct.error) as e:
            failed.append(f'{name}/{path}: {e}')
            continue
        index.write(f'{name}/{path}\t{img.width}x{img.height}\n')
        if img.width <= 64 and img.height <= 64:
            name += '_small'
        thumb = img.copy()
        thumb.thumbnail((cell, cell))
        pending.setdefault(name, []).append((path, thumb))
        if len(pending[name]) == cols * rows:
            flush(name)
    for name in list(pending):
        flush(name)
    index.close()
    print('sheets', n, 'failed', len(failed), failed[:5])


if __name__ == '__main__':
    sheets(sys.argv[1])
