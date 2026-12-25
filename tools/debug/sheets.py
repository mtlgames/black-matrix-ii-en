"""Pack pictures into review sheets at full size (used by sweep.py and tour.py).

pack(cells, out, width) writes out_00.png, out_01.png, ...: cells are (label, image), row by row, at most `width` px wide
and `height` px tall per sheet (readers shrink anything over 2000 px). Returns the sheets' paths.
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

BACK, LABEL = (60, 0, 60), 12


def pack(cells, out, width=1880, height=1900):
    rows, row, x = [], [], 0
    for label, image in cells:
        if row and x + image.width > width:
            rows.append(row)
            row, x = [], 0
        row.append((x, label, image))
        x += image.width + 6
    if row:
        rows.append(row)
    pages, page, y = [], [], 0
    for row in rows:
        tall = max(im.height for _, _, im in row) + LABEL + 4
        if page and y + tall > height:
            pages.append((page, y))
            page, y = [], 0
        page.append((y, row))
        y += tall
    if page:
        pages.append((page, y))
    paths = []
    for n, (page, tall) in enumerate(pages):
        wide = max(x + im.width for _, row in page for x, _, im in row)
        sheet = Image.new('RGB', (wide, tall), BACK)
        pen = ImageDraw.Draw(sheet)
        for y, row in page:
            for x, label, image in row:
                pen.text((x + 2, y), label, fill=(255, 255, 0))
                sheet.paste(image, (x, y + LABEL))
        path = Path(f'{out}_{n:02d}.png')
        path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(path)
        paths.append(path)
    return paths


def changed(a, b, share=0.004):
    """True when more than that share of the pixels differ visibly."""
    if a is None or a.size != b.size:
        return True
    diff = ImageChops.difference(a, b).convert('L').point(lambda v: 255 if v > 24 else 0)
    return diff.histogram()[255] > share * a.width * a.height


def steady(frames):
    """Of (label, image) frames in time order: the ones that stand still, each picture once, no black ones."""
    out, last = [], None
    for (label, image), after in zip(frames, [f[1] for f in frames[1:]] + [None]):
        if after is not None and changed(image, after) or not image.convert('L').point(lambda v: 255 if v > 40 else 0).getbbox():
            continue
        if changed(last, image):
            out.append((label, image))
            last = image
    return out
