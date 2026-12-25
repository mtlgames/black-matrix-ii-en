"""gfx_atlas.py: the words inside the menu and HUD images, in English. gfx.py runs it.

gfx/labels.tsv lists the plain labels (box, style, text). Here: how each style is drawn, and the images that need more:
kanji pairs that become one word (the ANP layout beside the image changes too), the name-entry keys, the memory card
warnings, the speaker plates and the staff roll.
"""
from functools import lru_cache

import numpy as np
from PIL import Image, ImageFilter

import groups
from gfx import CINZEL, NARROW, fit, font, ink_box, ramp, rows

SERIF, SERIF_IT = 'Tinos-Bold.ttf', 'Tinos-BoldItalic.ttf'
# style: font, sizes tried from the largest, mask options, outline radius
STYLES = {'sans': (NARROW, range(19, 10, -1), {}, 2), 'serif': (SERIF, range(18, 11, -1), {}, 1),
          'italic': (SERIF_IT, range(23, 14, -1), {}, 2), 'thin': (SERIF, range(14, 9, -1), {}, 0),
          'tall': (NARROW, range(23, 11, -1), {}, 1), 'small': (NARROW, range(15, 9, -1), {}, 0), 'mark': (NARROW, range(15, 8, -1), {}, 2),
          'panel': (NARROW, range(18, 9, -1), {}, 1),
          'report': (SERIF_IT, range(21, 11, -1), {}, 0), 'brush': (CINZEL, range(19, 10, -1), dict(weight=800), 5),
          'ember': (CINZEL, range(30, 18, -1), dict(weight=800), 0)}
WIDEST = {'italic': 206}  # world map: the black plate behind the name is narrower than the name's picture
EMBER = [(0,(0, 0, 0)), (.35, (70, 8, 0)), (.7, (190, 70, 10)), (1, (255, 150, 50))]
BRUSH = [(0, (0, 0, 0)), (.5, (60, 20, 2)), (1, (120, 54, 16))]
# rectangles of an image's own cut table that must be wider for the English: image -> {cut: rectangle}
CUTS = {'SYSTEM/1.0': {0: (480, 480, 16, 16)},  # a number's blank leading places: "or more" covers the old spot
        'SYSTEM/21.0': {24: (0, 192, 96, 32), 25: (96, 192, 96, 32)},
        'SYSTEM/24.1.4': {43: (160, 0, 52, 32), 44: (160, 32, 48, 32)}}


def grow(mask, r):
    """mask (L) spread by r pixels, round"""
    a = np.asarray(mask, np.float32)
    out = a.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if 0 < dx * dx + dy * dy <= r * r + 1:
                out = np.maximum(out, np.roll(a, (dy, dx), (0, 1)))
    return out


def smooth(a, hole):
    """a (h, w, 3) with the hole filled in from its rim"""
    a = a.astype(np.float32).copy()
    a[hole] = a[~hole].mean(0) if (~hole).any() else 0
    for _ in range(200):
        p = np.pad(a, ((1, 1), (1, 1), (0, 0)), 'edge')
        a[hole] = ((p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4)[hole]
    return a


def old_ink(a):
    """(box of the letters, colour of their upper half, of their lower half) in a piece of the original, or None"""
    lum = a[..., :3].max(-1).astype(int) * (a[..., 3] > 0)
    if lum.max() < 60:
        return None
    ink = lum >= max(lum.max() * .55, 60)
    ys, xs = np.flatnonzero(ink.any(1)), np.flatnonzero(ink.any(0))
    box = xs[0], ys[0], xs[-1] + 1, ys[-1] + 1
    mid = (box[1] + box[3]) // 2
    halves = [a[t:b][ink[t:b]][:, :3] for t, b in ((0, mid), (mid, len(a)))]
    # Latin strokes are thinner than the kanji's: the bright part of the old ink, or the word looks dimmer than it was
    return box, *[np.percentile(h if len(h) else a[ink][:, :3], 95, 0) for h in halves]


def lines_mask(text, style, width):
    """(the word's ink, its last baseline: tails of g and y don't count when the word is centred)"""
    name, sizes, kw, _ = STYLES[style]
    ms = [fit(t, name, sizes, width, **kw) for t in text.split('\\n')]
    h = max(ink_box(m)[1] - ink_box(m)[0] for m in ms)
    out = Image.new('L', (max(m.width for m in ms), (h + 5) * len(ms) - 5 + 8))
    for i, m in enumerate(ms):
        a, _ = ink_box(m)
        piece = m.crop((0, a - 2, m.width, min(m.height, a + h + 6)))
        out.paste(piece, ((out.width - m.width) // 2, 2 + i * (h + 5) - 2), piece)
    asc, desc = font(name, 100).getmetrics()
    return out, i * (h + 5) + 2 - a + round(m.height * asc / (asc + desc))


def label(im, box, align, style, text):
    """One label: the box is cleared (or its background mended), then the word is drawn where the Japanese was."""
    x, y, w, h = box
    a = np.asarray(im)[y:y + h, x:x + w].copy()
    seen = old_ink(a)
    edge = STYLES[style][3]
    solid = (a[..., 3] > 0).all()
    if style in ('panel', 'report'):
        lum = a[..., :3].max(-1)
        hole = np.ones((h, w), bool) if style == 'panel' else grow((lum > 105).astype(np.uint8) * 255, 4) > 0
        hole[[0, -1]] = hole[:, [0, -1]] = False
        fill = smooth(a[..., :3], hole)
        if style == 'report':  # the rim touches the bright rules: without a cap their grey smears up into a ghost box
            fill[hole] = np.minimum(fill[hole], np.percentile(a[..., :3][~hole], 50))
        a[..., :3] = fill
    else:
        a[:] = (0, 0, 0, 255) if solid else 0
    if text:
        (x0, y0, x1, y1), top, low = seen
        m, base = lines_mask(text, style, min(w - 2 * edge - 2, WIDEST.get(style, w)))
        t, b = ink_box(m)
        px = {'l': x0, 'c': (x0 + x1 - m.width) // 2, 'b': (w - m.width) // 2, 'l2': 2}[align]
        px = min(max(px, edge), w - m.width - edge)
        py = min(max((y0 + y1 - t - min(b, base) + 1) // 2, edge - t), h - b - edge)
        ink = Image.new('L', (w, h))
        ink.paste(m, (px, py), m)
        if style == 'mark':  # five letters in 26 pixels, over a portrait
            ink = ink.point(lambda v: min(255, v * 3 // 2))
            top, low = (np.minimum(c * 1.1, 255) for c in (top, low))
        a = draw(a, ink, top, low, style, edge)
    out = im.copy()
    out.paste(Image.fromarray(a), (x, y))
    return out


def draw(a, ink, top, low, style, edge):
    """the letters `ink` in the colours top -> low over the RGBA array a"""
    cov = np.asarray(ink, np.float32) / 255
    ys = np.flatnonzero((cov > .3).any(1))
    t = np.clip((np.arange(len(cov)) - ys[0]) / max(1, ys[-1] - ys[0]), 0, 1)[:, None, None]
    fill = np.asarray(top, np.float32) * (1 - t) + np.asarray(low, np.float32) * t
    rgb, alpha = a[..., :3].astype(np.float32), a[..., 3].astype(np.float32)
    if style in ('ember', 'brush'):
        r = 4 if style == 'ember' else 2.5
        halo = np.asarray(Image.fromarray(grow(ink, 2).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
        rgb = ramp(np.clip(halo * 1.4, 0, 1), EMBER if style == 'ember' else BRUSH)
        alpha = np.maximum(alpha, np.where(grow(ink, 7) > 40, 255, 0))
    elif style == 'report':
        halo = np.asarray(Image.fromarray(grow(ink, 1).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)), np.float32)
        rgb = rgb + (np.asarray(top) - rgb) * (halo / 255 * .45)[..., None]
    elif edge:
        rim = np.clip(grow(ink, edge) / 255 * 1.2, 0, 1)
        rgb = rgb * (1 - rim[..., None]) + 18 * rim[..., None]
        alpha = np.maximum(alpha, np.where(rim > .5, 255, 0))
    else:  # a shadow one pixel right and down
        dark = np.roll(cov, (1, 1), (0, 1))
        rgb = np.broadcast_to(np.asarray(low, np.float32) * .28, rgb.shape).copy()
        alpha = np.maximum(alpha, np.where(np.maximum(cov, dark) > .4, 255, 0))
    rgb = rgb * (1 - cov[..., None]) + fill * cov[..., None]
    rgb[alpha == 0] = 0
    return np.dstack([rgb, alpha]).clip(0, 255).astype(np.uint8)


@lru_cache(None)
def label_rows():
    out = {}
    for key, box, align, style, text in rows('labels.tsv'):
        if key[0] != '#':
            out.setdefault(key, []).append((tuple(map(int, box.split(','))), align, style, text))
    return out


def labels(im, key):
    """Every label of one image; each looks at the original for the place and colour of the Japanese."""
    out = im
    for box, align, style, text in label_rows()[key]:
        x, y, w, h = box
        done = label(im, box, align, style, text)
        out = out.copy()
        out.paste(done.crop((x, y, x + w, y + h)), (x, y))
    return out


# ---- menu plaques: an orange word over its own grey shade; a kanji pair was two sprites, the English word is one ----
# image: (layout, middle of the plaque, [(shade cuts, face cuts, word)])
WORDS = {
    'SYSTEM/24.3.0': ('SYSTEM/24.3.1', 9, [((3, 4), (5, 6), 'Status'), ((7,), (8,), 'Shop'), ((9,), (10,), 'Unit List'),
                      ((11,), (12,), 'Item List'), ((13, 14), (15, 16), 'Sword-Blood'), ((17,), (18,), 'Config'),
                      ((19,), (20,), 'Save'), ((21,), (22,), 'Load'), ((23, 24), (25, 26), 'Sortie')]),
    'SYSTEM/24.3.2': ('SYSTEM/24.3.3', -4, [((3, 4), (5, 6), 'Equip'), ((7, 8), (9, 10), 'Special'),
                      ((11,), (12,), 'Skills'), ((13, 14), (15, 16), 'Record')]),
    'SYSTEM/24.3.4': ('SYSTEM/24.3.5', -4, [((3, 4), (5, 6), 'Buy'), ((7, 8), (9, 10), 'Sell')]),
    'BATTLE/6.20.0': ('BATTLE/6.20.1', -4, [((3, 4), (5, 6), 'Move'), ((7, 8), (9, 10), 'Attack'),
                      ((11, 12), (13, 14), 'Special'), ((15, 16), (17, 18), 'Item'), ((19, 20), (21, 22), 'Status'),
                      ((23, 24), (25,), 'Stance')]),
    'BATTLE/6.20.2': ('BATTLE/6.20.3', -4, [((3, 4), (5, 6), 'Guard'), ((7, 8), (9, 10), 'Counter'),
                      ((11, 12), (13, 14), 'Evade')]),
    'BATTLE/6.20.4': ('BATTLE/6.20.5', 9, [((3,), (4,), 'Turn'), ((5,), (6,), 'Unit List'), ((7,), (8,), 'Item List'),
                      ((9,), (10,), 'Retry'), ((11, 12), (13, 14), 'Retreat'), ((15,), (16,), 'Config')]),
}
MIDDLE = 19  # y of the middle of the word on its plaque


@lru_cache(None)
def word_plan(key):
    """[(word mask, shade rectangle, face rectangle)]: shelves from y = 48 down, the plaque and arrows stay above"""
    _, middle, words = WORDS[key]
    pieces = []
    for _, _, text in words:
        # the narrow plaques are in images only 128 high
        m = fit(text, CINZEL, range(17 if middle < 0 else 20, 11, -1), 78 if middle < 0 else 100, weight=900)
        t, b = ink_box(m)
        pieces.append(m.crop((0, t, m.width, b)))
    out, x, y, row = [[None, None] for _ in words], 0, 48, 0
    for kind, pad in ((1, (0, 1)), (0, (4, 4))):  # faces first (one pixel for the shadow), then shades
        for i, m in enumerate(pieces):
            w, h = m.width + pad[0] + pad[1], m.height + pad[0] + pad[1]
            if x + w > 256:
                x, y, row = 0, y + row + 1, 0
            out[i][kind] = (x, y, w, h)
            x, row = x + w + 1, max(row, h)
        x, y, row = 0, y + row + 1, 0
    return [(m, *r) for m, r in zip(pieces, out)], y


def words(im, key):
    _, _, cuts = WORDS[key]
    plan, bottom = word_plan(key)
    assert bottom <= im.height + 1, (key, bottom)
    a = np.asarray(im).copy()
    a[48:] = 0
    # single cuts can sit beside the plaque too (6.20.0 cut 24): above y = 48 only the plaque and arrows stay
    if key == 'BATTLE/6.20.0':
        a[16:48, 112:160] = 0
        a[:32, 112:128] = 0
        a[32:48, 208:] = 0
    if key in ('SYSTEM/24.3.2',):
        a[32:48, 208:] = 0
    for (m, shade, face), _ in zip(plan, cuts):
        x, y, w, h = face
        ink = np.zeros((h, w), np.float32)
        ink[:m.height, :m.width] = np.asarray(m, np.float32) / 255
        drop = np.roll(ink, (1, 1), (0, 1))
        t = np.linspace(0, 1, h)[:, None, None]
        fill = np.array((255, 176, 84), np.float32) * (1 - t) + np.array((226, 122, 30), np.float32) * t
        rgb = np.array((92, 8, 0), np.float32) * (1 - ink[..., None]) + fill * ink[..., None]
        on = np.maximum(ink, drop) > .4
        a[y:y + h, x:x + w] = np.dstack([rgb, 255 * on]) * on[..., None]
        x, y, w, h = shade
        ink = np.zeros((h, w), np.uint8)
        ink[4:4 + m.height, 4:4 + m.width] = np.asarray(m)
        black, grey = grow(ink, 4) > 90, grow(ink, 3) > 90
        a[y:y + h, x:x + w] = np.where(grey[..., None], (120, 120, 120, 255), np.where(black[..., None], (16, 16, 16, 255), 0))
    return Image.fromarray(a.astype(np.uint8))


def word_layout(anp, key):
    _, middle, cuts = WORDS[key]
    plan, _ = word_plan(key)
    for (m, shade, face), (shades, faces, _) in zip(plan, cuts):
        for ids, rect, grown in ((shades, shade, 4), (faces, face, 0)):
            anp.cuts[ids[0]] = list(rect)
            seen = [s for f in anp.frames for s in f if s[4] == ids[0]]
            rest = min((f for f in anp.frames if any(s[4] == ids[0] for s in f)), key=len)
            home = next(s[1] for s in rest if s[4] == ids[0])  # the settled frame; the others shake around it
            for s in seen:
                s[1] += middle - m.width // 2 - grown - home
                s[2] = MIDDLE - m.height // 2 - grown
            for f in anp.frames:
                f[:] = [s for s in f if s[4] not in ids[1:]]


def hud_layout(anp):
    """BATTLE/6.10: "Paralysis" has a wider cut; the four pieces of スキャン are the letters of "Scan" """
    anp.cuts[4] = [192, 128, 64, 32]
    at = {13: -33, 14: -24, 15: -15, 16: -6}
    for f in anp.frames:
        for s in f:
            s[1] = -32 if s[4] == 4 else at.get(s[4], s[1])


# ---- battle card: "Chapter" [numeral] "-" [number]; the code draws the numeral at x 120 and the number at x 246 ----
CARD_X = 64  # where the code puts the card


def card(im):
    a = np.asarray(im).copy()
    a[:96, :384] = (0, 0, 0, 255)
    a[192:256, :288] = (0, 0, 0, 255)
    a[256:306, :192] = (0, 0, 0, 255)
    out = Image.fromarray(a)

    def bright(text, name, size, cx, cy, weight=None):
        m = fit(text, name, range(size, 10, -1), 262 if cx == 144 else 176, weight=weight)
        t, b = ink_box(m)
        ink = Image.new('L', im.size)
        ink.paste(m, (cx - m.width // 2, cy - (t + b) // 2), m)
        x, y = max(0, cx - m.width // 2 - 14), cy - 40
        return ink, (x, y, cx + m.width // 2 + 14, cy + 40)
    for text, cx, cy, size in (('Chapter', 64, 46, 24),('-', 160, 46, 30), ('Free Battle', 288, 46, 30),
                               ('Victory Condition', 144, 224, 30)):
        ink, box = bright(text, CINZEL, size, cx, cy, 700)
        light = np.asarray(ink.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(4)), np.float32) / 255 * 1.2
        y, x = np.mgrid[:im.height, :im.width]
        mesh = np.where((x % 2 == 0) & (y % 2 == 0), .8, 1.0) * np.where(y % 2, 1, .92)
        rgb = ramp(np.clip(light * mesh, 0, 1), [(0, (0, 0, 0)), (.5, (120, 64, 48)), (1, (226, 150, 120))])
        core = np.asarray(ink, np.float32)[..., None] / 255
        rgb = rgb * (1 - core) + np.array((255, 246, 232)) * core
        x0, y0, x1, y1 = box
        y0, y1 = max(0, y0), min(im.height, y1)
        piece = np.dstack([rgb, np.full(rgb.shape[:2], 255)]).astype(np.uint8)[y0:y1, x0:x1]
        base = np.asarray(out).copy()
        base[y0:y1, x0:x1] = np.maximum(base[y0:y1, x0:x1], piece)
        out = Image.fromarray(base)
    import gfx
    small = Image.new('L', (192, 50))
    m = fit('Target CT', CINZEL, range(24, 12, -1), 130, weight=800)
    small.paste(m, (96 - m.width // 2, 27 - sum(ink_box(m)) // 2), m)
    glow = np.asarray(gfx.glow(small.size, small, r=(1.4, 4)))
    base = np.asarray(out).copy()
    base[256:306, :192] = np.maximum(base[256:306, :192], glow)
    return Image.fromarray(base)


def card_layout(anp):
    chapter, = [s for s in anp.frames[0]]
    anp.cuts[0] = [0, 0, 128, 96]
    anp.cuts.append([128, 0, 64, 96])
    dash = list(chapter)
    chapter[1] -= 53
    dash[1] += 214 - 32 - CARD_X
    dash[4] = len(anp.cuts) - 1
    anp.frames[0].append(dash)


def condition(im, text):
    """BATTLE/50.5-50.10, flush left like the Japanese. BtlTtlMgr draws the first 408 px only (rect at 0x2c5c88)."""
    import gfx
    m = fit(text, CINZEL, range(36, 20, -1), 376, weight=800)
    core = Image.new('L', im.size)
    core.paste(m, (18, 46 - sum(ink_box(m)) // 2), m)
    a = np.asarray(gfx.glow(im.size, core, r=(1.8, 5))).copy()
    a[a[..., :3].max(-1) < 10] = 0  # these images are clear where nothing glows
    return Image.fromarray(a)


CONDITIONS = {5: 'Reach the Target Point', 6: 'Defeat All Enemies', 7: 'Defeat the Enemy Leader', 8: 'Defeat Ridiel',
              9: 'Defeat Forester', 10: 'Defeat Meldiez'}


# ---- Formation / Level Up plaques and their glows ----
def formation(im, _):
    a = np.asarray(im).copy()
    # box on the plaque, word, area the old glow covered, cut of the glow, where the layout puts that cut on the plaque
    for (x, y, w, h), text, (gx, gy, gw, gh), (cx, cy, cw, ch), (dx, dy), xscale in (
            ((24, 8, 96, 28), 'Formation', (158, 0, 98, 40), (160, 0, 96, 32), (24, 3), 0.75),
            ((20, 56, 102, 25), 'Level Up', (0, 96, 114, 32), (0, 96, 112, 32), (17, 4), 1.0)):
        piece = a[y:y + h, x:x + w].copy()
        _, top, low = old_ink(piece)
        hole = np.ones((h, w), bool)
        hole[[0, -1]] = hole[:, [0, -1]] = False
        piece[..., :3] = smooth(piece[..., :3], hole)
        m = fit(text, CINZEL, range(20, 9, -1), 84, weight=900, xscale=xscale)
        t, b = ink_box(m)
        ink = Image.new('L', (w, h))
        px, py = 72 - x - m.width // 2, 12 - (t + b) // 2
        ink.paste(m, (px, py), m)
        a[y:y + h, x:x + w] = draw(piece, ink, top, low, 'sans', 1)
        a[gy:gy + gh, gx:gx + gw] = 0
        ink = Image.new('L', (cw, ch))
        ink.paste(m, (x + px - dx, y % 48 + py - dy), m)
        a[cy:cy + ch, cx:cx + cw] = draw(np.zeros((ch, cw, 4), np.uint8), ink, (255, 236, 150), (255, 214, 110), 'ember', 0)
    return Image.fromarray(a)


def formation_layout(anp):
    anp.cuts[1] = [160, 0, 96, 32]
    for f in anp.frames:
        for s in f:
            if s[4] == 1:
                s[1] -= 10


# ---- status badges of the unit window: 20 x 20 tiles with one kanji -> two letters ----
BADGES = {(0, 0): 'Sp', (48, 0): 'St', (72, 0): 'Pa', (0, 24): 'Po', (56, 24): 'Sl'}


def badges(im, _):
    a = np.asarray(im).copy()
    for (x, y), text in BADGES.items():
        tile = a[y:y + 20, x:x + 20].astype(np.float32)
        inner = tile[4:16, 4:16, :3].reshape(-1, 3)
        lum = inner.sum(1)
        dark, light = inner[lum <= np.percentile(lum, 30)].mean(0), inner[lum >= np.percentile(lum, 70)].mean(0)
        back, front = (dark, np.minimum(light * 1.8, 255)) if text == 'Sp' else (light, dark * .45)  # letters are thinner than the kanji
        m = fit(text, NARROW, range(17, 9, -1), 15)
        t, b = ink_box(m)
        ink = Image.new('L', (18, 18))
        ink.paste(m, (9 - m.width // 2, 9 - (t + b) // 2), m)
        cov = np.asarray(ink, np.float32)[..., None] / 255
        tile[1:19, 1:19, :3] = back * (1 - cov) + front * cov
        a[y:y + 20, x:x + 20] = tile
    ink = Image.new('L', (24, 24))  # 封: glowing letters without a tile
    m = fit('Se', NARROW, range(20, 9, -1), 17)
    t, b = ink_box(m)
    ink.paste(m, (11 - m.width // 2, 11 - (t + b) // 2), m)
    a[:24, 24:48] = draw(np.zeros((24, 24, 4), np.uint8), ink, (255, 236, 170), (255, 190, 90), 'sans', 2)
    return Image.fromarray(a)


# ---- name entry: the three pages show the Latin keys of groups.LATIN_GRID; tiles that exist are reused ----
OLD_KEYS = ('ABCDEabcde', 'FGHIJfghij', 'KLMNOklmno', 'PQRSTpqrst', 'UVWXYuvwxy', 'Z    z    ', '12345     ',
            '67890     ', ' : ?! -/@ ')
KEY_X = [39 * i + 16 * (i > 4) for i in range(10)]


def keys(im, page):
    src = np.asarray(page)
    have = {c: (KEY_X[i], 39 * r) for r, row in enumerate(OLD_KEYS) for i, c in enumerate(row) if c != ' '}
    a = np.asarray(im).copy()
    blank = src[195:218, 39:62].copy()

    def key(text, w):
        tile = np.concatenate([blank] * 2, 1)[:, :w].copy()
        if text:
            m = fit(text, NARROW, range(19, 10, -1), w - 4)
            t, b = ink_box(fit('H', NARROW, range(19, 18, -1), 40)) if w < 30 else ink_box(m)
            ink = Image.new('L', (w, 23))
            ink.paste(m, (w // 2 - m.width // 2, 12 - (t + b) // 2), m)
            cov = np.asarray(ink, np.float32)[..., None] / 255
            tile[..., :3] = tile[..., :3] * (1 - cov) + np.array((226, 160, 96)) * cov
        return tile
    for r, row in enumerate(groups.LATIN_GRID):
        for i, c in enumerate(row):
            x, y = KEY_X[i], 39 * r
            if c in have:
                hx, hy = have[c]
                a[y:y + 23, x:x + 23] = src[hy:hy + 23, hx:hx + 23]
            else:
                a[y:y + 23, x:x + 23] = key(c.strip(), 23)
    for r, text in enumerate(('ABC', '', '', 'Next', 'Back', 'Delete', 'Done')):
        a[39 * r:39 * r + 23, 422:468] = key(text, 46)
    return Image.fromarray(a)


# ---- memory card warnings: the four share one background, so most of it shows in one or another ----
WARNINGS = {0: ['There is no memory card (PS2)', 'in either memory card slot.'],
            1: ['The memory card (PS2) in memory card', 'slot 1 does not have enough free space.'],
            2: ['The memory card (PS2) in memory card', 'slot 2 does not have enough free space.'],
            3: ['The memory cards (PS2) in memory card', 'slots 1 and 2 do not have enough free space.']}
NEEDS = ['Saving BLACK/MATRIX II data requires', 'at least 66KB of free space.']


def paint_glow(a, box, ink, halo, core):
    """dark letters in a bright halo over the RGBA array a; ink fills the box"""
    x, y, w, h = box
    piece = a[y:y + h, x:x + w, :3].astype(np.float32)
    fat = Image.fromarray(grow(ink, 2).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))
    light = np.clip(np.asarray(fat, np.float32) / 255 * 1.25, 0, 1)[..., None]
    piece = piece * (1 - light) + ramp(light[..., 0], halo) * light
    cov = np.asarray(ink, np.float32)[..., None] / 255
    a[y:y + h, x:x + w, :3] = (piece * (1 - cov) + np.array(core) * cov).clip(0, 255)


def warning(im, n, all4):
    stack = np.stack([np.asarray(p)[..., :3] for p in all4]).astype(np.int32)
    a = np.asarray(im).copy()
    x, y, w, h = 40, 110, 560, 242
    piece = stack[:, y:y + h, x:x + w]
    best = np.full((h, w), 1 << 30)
    back = np.zeros((h, w, 3), np.float32)
    for i, j in ((0, 1), (0, 3), (1, 3)):  # 1 and 2 differ by one digit
        d = np.abs(piece[i] - piece[j]).sum(-1) + np.maximum(0, piece[i].max(-1) - 120) * 2
        take = d < best
        best[take], back[take] = d[take], piece[i][take]
    a[y:y + h, x:x + w, :3] = smooth(back, best > 60)
    gold = [(0, (120, 40, 0)), (.5, (255, 170, 70)), (1, (255, 250, 220))]
    lines = WARNINGS[n] + [''] + NEEDS
    top = 230 - 34 * len(lines) // 2 + 6
    for i, text in enumerate(lines):
        if text:
            m = fit(text, SERIF_IT, range(28, 20, -1), 540)
            ink = Image.new('L', (w, 34))
            ink.paste(m, (w // 2 - m.width // 2, 24 - ink_box(fit('H', SERIF_IT, [28], 99))[1]), m)
            paint_glow(a, (x, top + 34 * i, w, 34), ink, gold, (30, 10, 4))
    bx, by, bw, bh = 476, 356, 140, 36
    old = a[by:by + bh, bx:bx + bw].astype(int)
    blue = (old[..., 2] > old[..., 0] + 20).astype(np.uint8) * 255
    a[by:by + bh, bx:bx + bw, :3] = smooth(old[..., :3], grow(blue, 4) > 0)
    m = fit('Check Again', SERIF_IT, range(26, 18, -1), 128)
    ink = Image.new('L', (bw, bh))
    ink.paste(m, (4, bh // 2 - sum(ink_box(m)) // 2 + 1), m)
    paint_glow(a, (bx, by, bw, bh), ink, [(0, (0, 30, 140)), (.5, (70, 140, 255)), (1, (235, 246, 255))], (12, 6, 10))
    return Image.fromarray(a)


# ---- speaker plates: 32 names over one bar of dithered red ----
SPEAKERS = ('Vidia|Gilvise|Jenarose|Parge|Uni|Forester|Deel|Phyllis|Ridiel|Angela|Langer|Milulu|Mariage|Saphael|Elrazak|'
            'Meldiez|Black-Wing Man|Black-Wing Woman|White-Wing Man|White-Wing Woman|Holy Knight|Paladin|'
            'Holy Knight Captain|Automaton|Girl|Muscular Man|Faust|Reserved|Reserved|Reserved|Reserved').split('|')


def speakers(im, n, all4):
    a = np.asarray(im).copy()
    tiles = np.concatenate([np.asarray(p)[:256, :192].reshape(8, 32, 192, 4) for p in all4])[:31]
    alpha = tiles[..., 3].min(0)  # opaque in every tile = the bar; the portrait shows through the rest
    tiles = tiles[..., :3].astype(np.int32)
    red = tiles[..., 0] - tiles[..., 2]
    back = np.zeros((32, 192, 3), np.uint8)
    strong = (red > 24) & (tiles[..., 0] < 170)
    count = strong.sum(0)
    med = np.where(strong[..., None], tiles, 0).sum(0) / np.maximum(count, 1)[..., None]
    back[count >= 3] = med[count >= 3]
    for i in range(8):
        k = 8 * n + i
        if k >= len(SPEAKERS):
            break
        m = fit(SPEAKERS[k], NARROW, range(23, 12, -1), 166, slant=.25)
        t, b = ink_box(fit('H', NARROW, [23], 99))
        ink = Image.new('L', (192, 32))
        ink.paste(m, (94 - m.width // 2, 15 - (t + b) // 2), m)
        plate = np.dstack([back, alpha])
        a[32 * i:32 * i + 32, :192] = draw(plate, ink, (236, 236, 236), (150, 150, 150), 'sans', 2)
    return Image.fromarray(a)


# ---- staff roll: the katakana company names, set in letters cut from the English around them ----
def letters(page, box, word):
    """{letter: crop} of an English word on a staff page"""
    x, y, w, h = box
    a = np.asarray(page.convert('L'))[y:y + h, x:x + w]
    cols = (a > 60).any(0)
    edges = np.flatnonzero(np.diff(np.concatenate([[0], cols.astype(int), [0]])))
    runs = list(zip(edges[::2], edges[1::2]))
    assert len(runs) == len(word), (word, runs)
    out = {}
    for c, (l, r) in zip(word, runs):
        ys = np.flatnonzero((a[:, l:r] > 60).any(1))
        out.setdefault(c, Image.fromarray(a[ys[0]:ys[-1] + 1, l:r]))
    return out


def set_word(a, alphabet, word, x, y, width, height, fill=False):
    """word from (x, y): letters scaled to one height, in at most width; fill: spread evenly over the whole width"""
    pieces = [alphabet[c].resize((max(1, round(alphabet[c].width * height / alphabet[c].height)), height), Image.LANCZOS)
              for c in word]
    gap = max(1, round(height * .09))
    total = sum(p.width + gap for p in pieces)
    if total > width:
        pieces = [p.resize((max(1, int(p.width * (width - gap * len(pieces)) / (total - gap * len(pieces)))), height),
                           Image.LANCZOS) for p in pieces]
    if fill:
        gap = (width - sum(p.width for p in pieces)) / (len(pieces) - 1)
    ink = Image.new('L', (a.shape[1], a.shape[0]))
    for p in pieces:
        ink.paste(p, (round(x), y))
        x += p.width + gap
    on = grow(ink, 2) > 60  # white on a black rim, clear elsewhere
    a[on] = np.dstack([np.asarray(ink)] * 3 + [np.full(on.shape, 255, np.uint8)])[on]


def staff(im, n, pages):
    abc = letters(pages[14], (24, 14, 220, 36), 'MANAGEMENT')
    abc |= letters(pages[20], (8, 176, 190, 60), 'PUBLISHER')
    abc |= letters(pages[20], (218, 176, 76, 60), 'NEC')
    a = np.asarray(im).copy()
    small = {14: ((196, 128), (169, 188), (213, 248), (187, 308), (257, 367)), 16: ((178, 117), (231, 183), (275, 242))}
    for x, y in small.get(n, ()):
        a[y:y + 24, x:x + 115] = 0
        set_word(a, abc, 'INTERCHANNEL', x + 3, y + 4, 106, 14, fill=True)
    if n == 19:
        a[185:240, 276:480] = 0
        f = dict(abc, F=letter_f(pages[16]), **{'-': Image.new('L', (8, 24))})
        f['-'].paste(224, (0, 11, 8, 14))
        set_word(a, f, 'FLIGHT-PLAN', 282, 196, 196, 24)
    if n == 20:
        a[185:240, 294:510] = 0
        set_word(a, abc, 'INTERCHANNEL', 304, 192, 200, 26)
    return Image.fromarray(a)


def letter_f(page):
    a = np.asarray(page.convert('L'))[86:120, 316:329]
    ys, xs = np.flatnonzero((a > 60).any(1)), np.flatnonzero((a > 60).any(0))
    return Image.fromarray(a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1])


def images(src):
    """id -> function of the original image; src(id) decodes another original"""
    out = {k: lambda im, k=k: labels(im, k) for k in label_rows()}
    out |= {k: lambda im, k=k: words(im, k) for k in WORDS}
    out['SYSTEM/24.1.8'] = lambda im: formation(im, 0)
    out['SYSTEM/24.1.10'] = lambda im: badges(im, 0)
    out['BATTLE/50.0'] = card
    out |= {f'BATTLE/50.{n}': lambda im, t=t: condition(im, t) for n, t in CONDITIONS.items()}
    out |= {f'SYSTEM/14.{n}': lambda im: keys(im, src('SYSTEM/14.5')) for n in (3, 4, 5)}
    out |= {f'SYSTEM/23.{n}': lambda im, n=n: warning(im, n, [src(f'SYSTEM/23.{i}') for i in range(4)]) for n in range(4)}
    out |= {f'SYSTEM/24.5.{11 + n}': lambda im, n=n: speakers(im, n, [src(f'SYSTEM/24.5.{11 + i}') for i in range(4)])
            for n in range(4)}
    out |= {f'SYSTEM/7.{n}': lambda im, n=n: staff(im, n, {i: src(f'SYSTEM/7.{i}') for i in (14, 16, 20)})
            for n in (14, 16, 19, 20)}
    return out


def layouts():
    """id of an ANP -> function that edits the parsed layout in place"""
    out = {v[0]: lambda a, k=k: word_layout(a, k) for k, v in WORDS.items()}
    return out | {'SYSTEM/24.1.9': formation_layout, 'BATTLE/6.10': hud_layout,'BATTLE/50.3': card_layout}
