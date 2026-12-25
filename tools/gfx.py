"""gfx.py: the Japanese artwork redrawn in English (survey: docs/re/graphics.md; texts: gfx/*.tsv and the sections below).

`python -X utf8 tools/gfx.py [PREFIX]` draws every image (or those whose id starts with PREFIX, e.g. SYSTEM/24) to
work/gfx/en beside sheet_*.png, Japanese above English. The build calls apply(): images are found by content, so every
copy of one in the archives is replaced. Menus, HUD, plates and warnings: gfx_atlas.py.
"""
import hashlib
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import anp
import dat
import rwi

ROOT = Path(__file__).resolve().parents[1]
ARCHIVES = ('SYSTEM', 'BATTLE', 'EVENT')
CINZEL, PLAYFAIR, NARROW = 'Cinzel-wght.ttf', 'PlayfairDisplay-Italic-wght.ttf', 'PTSansNarrow-Bold.ttf'
SS = 4  # letters are drawn this many times larger and reduced


def font(name, size, weight=None):
    f = ImageFont.truetype(str(ROOT / 'fonts' / name), size)
    if weight:
        f.set_variation_by_axes([weight])
    return f


def mask(text, name, size, weight=None, slant=0.0, xscale=1.0, spacing=0):
    """The ink of one line of text as an L image cropped to the line's box: height is the font's, not the letters'."""
    f = font(name, size * SS, weight)
    asc, desc = f.getmetrics()
    w = sum(f.getlength(c) + spacing * SS for c in text) if spacing else f.getlength(text)
    pad = 2 * size * SS
    im = Image.new('L', (int(w) + 2 * pad, asc + desc))
    d = ImageDraw.Draw(im)
    if spacing:
        x = pad
        for c in text:
            d.text((x, 0), c, 255, font=f)
            x += f.getlength(c) + spacing * SS
    else:
        d.text((pad, 0), text, 255, font=f)
    if slant:
        im = im.transform(im.size, Image.AFFINE, (1, slant, -slant * asc, 0, 1, 0), Image.BICUBIC)
    x0, _, x1, _ = im.getbbox() or (0, 0, 1, 1)
    im = im.crop((x0, 0, x1, im.height))
    return im.resize((max(1, round(im.width / SS * xscale)), round(im.height / SS)), Image.LANCZOS)


def fit(text, name, sizes, width, **kw):
    """mask() at the first size whose ink is at most width wide; the last size is condensed if it must be."""
    for size in sizes:
        m = mask(text, name, size, **kw)
        if m.width <= width:
            return m
    return mask(text, name, sizes[-1], xscale=width / m.width, **kw)


def ink_box(m):
    """(top, bottom) of the ink rows"""
    _, a, _, b = m.point(lambda v: 255 * (v > 60)).getbbox()
    return a, b


def place(size, m, cx, top):
    im = Image.new('L', size)
    im.paste(m, (round(cx - m.width / 2), top), m)
    return im


def ramp(values, stops):
    """0..1 -> colours along [(position, (r, g, b))]"""
    xs = [s[0] for s in stops]
    return np.stack([np.interp(values, xs, [s[1][c] for s in stops]) for c in range(3)], -1)


def encode(leaf, img):
    """img (RGBA, same size) in the 8-bit form and palette of the original leaf; unchanged pixels keep their index."""
    w, h = img.size
    old = np.array(rwi.decode(leaf)).reshape(-1, 4)
    new = np.array(img.convert('RGBA')).reshape(-1, 4).copy()
    new[..., 3] = np.where(new[..., 3] >= 128, 255, 0) if set(np.unique(old[..., 3])) <= {0, 255} else new[..., 3]
    pal_at, pix_at = int.from_bytes(leaf[0x24:0x28], 'little'), int.from_bytes(leaf[0x28:0x2c], 'little')
    pal = np.frombuffer(leaf, np.uint8, 1024, pal_at).reshape(-1, 4).astype(np.int32)
    pix = np.frombuffer(leaf, np.uint8, w * h, pix_at).copy()
    changed = np.flatnonzero((new != old).any(1) & ~((new[:, 3] == 0) & (old[:, 3] == 0)))
    colours, back = np.unique(new[changed], axis=0, return_inverse=True)
    c = colours.astype(np.int32)
    best = np.empty(len(c), np.uint8)
    for i in range(0, len(c), 4096):
        d = c[i:i + 4096, None, :] - pal[None]
        # a clear pixel has no colour; alpha weighs most, so ink never lands on a clear entry
        cost = (d[..., :3] ** 2 * (3, 4, 2)).sum(-1) * (c[i:i + 4096, None, 3] > 0) + 64 * d[..., 3] ** 2
        best[i:i + 4096] = cost.argmin(1)
    pix[changed] = best[back.ravel()]
    return leaf[:pix_at] + pix.tobytes() + leaf[pix_at + w * h:]


def rows(name):
    for line in (ROOT / 'gfx' / name).read_text(encoding='utf-8').splitlines():
        if line:
            yield line.split('\t')


# ---- battle titles: a dark core in a glowing outline, seen through a mesh, on black (BATTLE/N.3) ----
GLOW = [(0, (0, 0, 0)), (.18, (60, 12, 4)), (.42, (190, 52, 20)), (.62, (255, 116, 60)), (.8, (255, 186, 120)),
        (1, (255, 252, 214))]


def glow(shape, core, stops=GLOW, r=(2.2, 6)):
    """core = L mask of the letters over the whole image"""
    def blur(im, radius):
        return np.asarray(im.filter(ImageFilter.GaussianBlur(radius)), np.float32) / 255
    fat = core.filter(ImageFilter.MaxFilter(7))
    light = blur(fat, r[0]) * .95 + blur(fat, r[1]) * .45
    light = np.clip(light, 0, 1) - .97 * blur(core, .8)
    y, x = np.mgrid[:shape[1], :shape[0]]
    mesh = np.where((x % 2 == 0) & (y % 2 == 0), .74, 1.0) * np.where(y % 2, 1, .95)
    return Image.fromarray(ramp(np.clip(light, 0, 1) * mesh, stops).astype(np.uint8)).convert('RGBA')


def title(old, text):
    lines = text.split('\\n')
    core = Image.new('L', old.size)
    sizes = range(58, 35, -2) if len(lines) == 1 else range(42, 27, -2)
    ms = [fit(t, CINZEL, sizes, 540, weight=800) for t in lines]
    h = min(ink_box(m)[1] - ink_box(m)[0] for m in ms)
    step = h + 18
    top = 64 - (step * (len(ms) - 1) + h) // 2
    for i, m in enumerate(ms):
        core.paste(m, (round(288 - m.width / 2), top + i * step - ink_box(m)[0]), m)
    return glow(old.size, core)


# ---- location plates: a gradient italic over the stone banner (EVENT/N.1); only the top 64 rows change ----
FIRE = dict(top=(255, 252, 214), low=(255, 158, 74), halo=[(0, (0, 0, 0)), (.4, (96, 10, 0)), (1, (214, 70, 14))])
WATER = dict(top=(236, 250, 255), low=(96, 176, 255), halo=[(0, (0, 0, 0)), (.4, (0, 12, 110)), (1, (20, 70, 220))])


def plate(old, text, style):
    m = fit(text, PLAYFAIR, range(38, 23, -1), 296, weight=900)
    a, b = ink_box(m)
    ink = place((512, 64), m, 224, 28 - (a + b) // 2)
    clear = np.asarray(old)[0, 0, 3] == 0
    cov = np.asarray(ink, np.float32)[..., None] / 255
    t = np.clip((np.arange(64) - 14) / 28, 0, 1)[:, None, None]
    fill = np.array(style['top'], np.float32) * (1 - t) + np.array(style['low'], np.float32) * t
    halo = np.asarray(ink.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(2.2)), np.float32) / 255
    back = ramp(np.clip(halo * 1.15, 0, 1), style['halo'])
    rgb = fill * cov + back * (1 - cov)
    alpha = np.full((64, 512), 255, np.uint8)
    if clear:
        alpha = np.where(np.asarray(ink.filter(ImageFilter.MaxFilter(7))) > 60, 255, 0).astype(np.uint8)
        rgb[alpha == 0] = 0
    out = old.copy()
    out.paste(Image.fromarray(np.dstack([rgb.astype(np.uint8), alpha])), (0, 0))
    return out


def images(src):
    """id -> function of the original image; src(id) decodes another original"""
    import gfx_atlas
    out = {f'BATTLE/{n}.3': lambda im, t=en: title(im, t) for n, _, en in rows('titles.tsv')}
    out |= {f'EVENT/{n}.1': lambda im, t=en, s=WATER if n in ('3', '116') else FIRE: plate(im, t, s)
            for n, _, en in rows('places.tsv')}
    return out | gfx_atlas.images(src)


def set_cuts(leaf, cuts):
    """the image's own table of rectangles (count at +0x20, offset at +0x2c) with some replaced"""
    out, at = bytearray(leaf), int.from_bytes(leaf[0x2c:0x30], 'little')
    for i, rect in cuts.items():
        assert i < int.from_bytes(leaf[0x20:0x24], 'little')
        struct.pack_into('<4H', out, at + 8 * i, *rect)
    return bytes(out)


def redrawn(files, only=None):
    """{sha1 of the original leaf: (id, new leaf)} for every image and layout (only: ids that start with it)"""
    import gfx_atlas
    leaves = {f"{name}/{'.'.join(map(str, path))}": leaf for name in ARCHIVES
              for path, leaf in dat.walk((files / f'{name}.DAT').read_bytes()) if leaf[:4] in (b'RWI ', b'ANP ')}
    out = {}
    plans = images(lambda key: rwi.decode(leaves[key])) | gfx_atlas.layouts()
    for key, plan in plans.items():
        if only and not key.startswith(only):
            continue
        leaf = leaves[key]
        if leaf[:4] == b'ANP ':
            layout = anp.Anp(leaf)
            plan(layout)
            new = layout.build()
        else:
            new = set_cuts(encode(leaf, plan(rwi.decode(leaf))), gfx_atlas.CUTS.get(key, {}))
        digest = hashlib.sha1(leaf).digest()
        if digest in out and out[digest][1] != new:
            sys.exit(f'{key} is the same file as {out[digest][0]} but is redrawn differently')
        out[digest] = key, new
    return out


def swap(tree, new):
    """an unpacked archive with every copy of a redrawn file replaced"""
    if isinstance(tree, tuple):
        return tree[0], [swap(t, new) for t in tree[1]]
    hit = tree and tree[:4] in (b'RWI ', b'ANP ') and new.get(hashlib.sha1(tree).digest())
    return hit[1] if hit else tree


def apply(files):
    """Put the English artwork into the archives of an unpacked disc."""
    files = Path(files)
    new = redrawn(files)
    for name in ARCHIVES:
        path = files / f'{name}.DAT'
        path.write_bytes(dat.build(swap(dat.unpack(path.read_bytes()), new)))


def main(out, only=None):
    out.mkdir(parents=True, exist_ok=True)
    pairs = {}
    files = ROOT / 'work/iso/files'
    new = redrawn(files, only)
    for name in ARCHIVES:
        for path, leaf in dat.walk((files / f'{name}.DAT').read_bytes()):
            hit = new.get(hashlib.sha1(leaf).digest())
            if hit and leaf[:4] == b'RWI ' and hit[0] not in pairs:
                pairs[hit[0]] = rwi.decode(leaf), rwi.decode(hit[1])
    for key, (_, en) in pairs.items():
        en.save(out / f"{key.replace('/', '_')}.png")
    groups = {}
    for key, pair in pairs.items():
        kind = 'title' if key.startswith('BATTLE/') and key.endswith('.3') else 'place' if key.startswith('EVENT') else key
        groups.setdefault(kind.replace('/', '_'), []).append((key, pair))
    for kind, items in groups.items():
        crop = {'title': (0, 0, 576, 128), 'place': (40, 0, 408, 64)}.get(kind)
        cells = [(k, [p.crop(crop) if crop else p for p in pair]) for k, pair in items]
        w, h = cells[0][1][0].size
        cols = 3 if kind == 'title' else 4 if kind == 'place' else 1
        n = -(-len(cells) // cols)
        sheet = Image.new('RGB', (cols * (w + 6), n * (2 * h + 18)), (60, 90, 60))
        d = ImageDraw.Draw(sheet)
        for i, (k, (jp, en)) in enumerate(cells):
            x, y = i % cols * (w + 6), i // cols * (2 * h + 18)
            d.text((x, y), k, (255, 255, 0))
            sheet.paste(jp, (x, y + 12), jp)
            sheet.paste(en, (x, y + 14 + h), en)
        sheet.save(out / f'sheet_{kind}.png')
    print(f'{len(pairs)} images, {len(new) - len(pairs)} layouts in {out}')


if __name__ == '__main__':
    main(ROOT / 'work/gfx/en', *sys.argv[1:2])
