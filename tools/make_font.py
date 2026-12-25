"""Draw the Latin glyphs -> asm/latin.bin, appended by the build to the game's font (127 glyphs, codes 0x01-0x7f).

`python -X utf8 tools/make_font.py [--sheet work/font/latin.png]` (needs Pillow; the .bin is committed)
Same cell as the game: 27x27, 1 bit, 4 bytes per row, MSB left. The low 5 bits of the first row hold the advance.
"""
import argparse
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FONT = ROOT / 'fonts/PTSansNarrow-Bold.ttf'
OUT = ROOT / 'asm/latin.bin'
SIZE, BASELINE, CELL, COUNT = 23, 21, 27, 127
EXTRA = '“”‘’—…é×'  # codes 0x01, 0x02, ... (0x20-0x7e are ASCII)
CHARS = {chr(c): c for c in range(0x20, 0x7f)} | {ch: i + 1 for i, ch in enumerate(EXTRA)}


def advances(blob=None):
    """char -> advance in pixels, read from the committed glyphs."""
    blob = blob or OUT.read_bytes()
    return {ch: blob[(c - 1) * CELL * 4 + 3] & 31 for ch, c in CHARS.items()}


def draw():
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(str(FONT), SIZE)
    out = bytearray(COUNT * CELL * 4)
    for ch, code in CHARS.items():
        im = Image.new('1', (64, CELL), 0)
        d = ImageDraw.Draw(im)
        d.fontmode = '1'
        d.text((16, BASELINE), ch, font=font, fill=1, anchor='ls')
        box = im.getbbox()
        # one clear column left of the ink, and one for the shadow plus none more on the right
        left = box[0] if box else 16
        width = box[2] - box[0] if box else 4
        adv = min(width + 2, CELL)
        assert width + 1 <= CELL, ch
        for y in range(CELL):
            bits = 0
            for x in range(width if box else 0):
                bits |= (im.getpixel((left + x, y)) != 0) << (31 - x)
            assert not bits & 31
            struct.pack_into('>I', out, ((code - 1) * CELL + y) * 4, bits | (adv if y == 0 else 0))
    return bytes(out)


def sheet(blob, path):
    from PIL import Image
    im = Image.new('L', (16 * 30, 8 * 30), 60)
    for i in range(COUNT):
        for y in range(CELL):
            row = struct.unpack_from('>I', blob, (i * CELL + y) * 4)[0]
            for x in range(CELL):
                im.putpixel(((i + 1) % 16 * 30 + x, (i + 1) // 16 * 30 + y), 255 if row >> (31 - x) & 1 else 0)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    im.save(path)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--sheet', help='also render the glyphs to this PNG')
    args = ap.parse_args()
    data = draw()
    OUT.write_bytes(data)
    if args.sheet:
        sheet(data, args.sheet)
    print(OUT.name, len(data), 'bytes; average advance a-z:', sum(advances(data)[chr(c)] for c in range(97, 123)) / 26)
