"""Every screen that isn't a story text box (those: sweep.py), on review sheets, English and Japanese side by side.

`python -X utf8 tools/debug/tour.py [--jp] [--only cards,menus] [--jobs 8]`
  work/qa/tour/<group>_NN.png        sheets of the built disc; --jp: the original disc, in work/qa/tour_jp/, with the
                                     same pictures in the same places (run the English tour first: it picks them)
  work/qa/runs/<en|jp>/<run>/        frames, log.txt and states of each run
  work/qa/cover/tour/<run>/log.txt   "TEXT <address>": the strings of the EXE and the tables that were drawn
  build/strings_ui.tsv               id and address of those strings, for the skill's textcover.py
Exit 1 when a run ended early or gave no picture.
"""
import argparse
import csv
import functools
import json
import os
import re
import shutil
import struct
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / 'tools'))

from PIL import Image  # noqa: E402

import dat  # noqa: E402
import disc  # noqa: E402
import elfsym  # noqa: E402
import entext  # noqa: E402
import force  # noqa: E402
import insert  # noqa: E402
import lint_text  # noqa: E402
import pages  # noqa: E402
import sheets  # noqa: E402
import walk  # noqa: E402
import warm  # noqa: E402

QA = ROOT / 'work/qa'
TABLES = {'weapon': 0x371600, 'armor': 0x370660, 'accessory': 0x36fd00, 'item': 0x36f490, 'skill': 0x367680}
BOXED = {'message', 'help', 'battle_report', 'cult_result', 'config_help'}
PLATE = '09/30 {0};09/31;09/32 0;09/34 0;09/43;09/3d 0;09/35 0;09/33 0'
SCENES = ('WMAP', 'battle', 'camp_status', 'camp_config', 'camp_save', 'camp_load', 'camp_items', 'name_entry')
# presses from a scene's state: tools/debug/walk.py
WALKS = {
    'hero': 'camp_status: circle circle+200 triangle cross down circle',
    'schools': 'camp_status: circle down down circle+160 down down down down down down',
    'record': 'camp_status: circle down down down circle+160',
    'config': 'camp_config: down down down down down down down',
    'save': 'camp_save: circle+200 up+40 circle+60 ' + 'circle+90 ' * 5 + 'up+30 circle+60 circle+90 circle+90 cross+90 '
            'down+40 circle+200 circle+90 up+30 circle+60 circle+90 circle+200',
    'load': 'camp_load: circle+200 circle+200 circle+200 circle+200',
    'names': 'name_entry: right right down down circle square triangle start',
    'world': 'WMAP: start+120 down down down',
    'battle': 'battle: cross cross+160 circle+160 square select+160 cross triangle start',
    'stance': 'battle: up+60 circle+120 up+30 down+30 down+30 circle+200',
    'enemy': 'battle: up-60 circle-420 ' + 'left+60 down+60 circle+200 cross+100 ' + 'left+60 down+60 ' * 2 + 'circle+200',
    'attack': 'battle: cross down circle cross down down circle cross down circle+160 cross cross down circle',
}
# the same with a variable of poke.lua: text that needs a long playthrough
POKES = {
    'slots': ('camp_save: circle-200 circle-200 circle+200 down+60 circle+200', ['SLOTS=1']),
    'titles': ('battle: ' + 'circle+80 cross-60 ' * 5, ['TITLES=152']),
    'ailments': ('battle: ' + 'cross-94 circle+94 ' * 7, ['AILMENTS=200']),
    'savepoints': ('camp_save: circle-200 up-40 circle-60 ' + 'circle-90 ' * 6 + 'select+90 '
                   + 'circle-60 up-30 circle-240 circle-90 select+60 ' * 11, ['SAVES=1']),
    **{f'question_{n}': ('battle: select+90 circle+100', [f'REPORT={n}', 'ASK=20']) for n in range(10)},
}
# the same, from the fullest camp there is (stress.lua): 13 units with the longest names, every item, all skills
FULL = {
    'full_units': 'down+30 down+30 circle+200 triangle triangle triangle down-14*10 down down',
    'full_status': 'circle+200 right right circle circle circle down+30 down+30 down+30 square cross cross cross',
    'full_schools': 'circle+200 circle+200 down down circle+160 down down down down down down',
    'full_items': 'down+30 down+30 down+30 circle+200 ' +'down-14*11 down+30 ' * 29 + 'circle',
    'full_skills': 'down+30 down+30 down+30 circle-200 ' + 'square+40 down+20 cross-30 down-14*3 ' * 13
                   + 'square+40 down+20 cross-30 down-14 ' * 14,
    'full_shop': 'down+30 circle+200 circle circle down circle up circle cross cross cross down circle circle',
    'full_blood': 'down+30 down+30 down+30 down+30 circle+200 circle circle circle circle triangle circle circle',
    'full_sortie': 'up+30 circle+300 right circle right circle start',
}


def rows(name):
    with open(ROOT / 'gfx' / name, encoding='utf-8') as f:
        return [int(r[0]) for r in csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE) if r and r[0].isdigit()]


def lua(values):
    return '{' + ','.join(lua(v) if isinstance(v, (list, tuple, bytes)) else str(v) for v in values) + '}'


def text_rows():
    """(id, address, group, jp, en) of every translated string of the EXE and the tables, where the game keeps it."""
    layout = {doc['source']: doc for _, doc in insert.scripts()}
    names = {n: json.loads((ROOT / f'script/table/{n}.json').read_text('utf-8')) for n in TABLES}
    at = {s['id']: int(s['addr'], 16) for s in layout['SLPS_201.87']['strings']}
    for n, doc in names.items():
        at |= {s['id']: TABLES[n] + s['off'] - doc['header'] for s in doc['strings']}
    return [(i, at[i], group, jp, en) for i, group, jp, en in lint_text.records() if i in at and en]


def widest(rows_, group, count):
    return sorted((r for r in rows_ if r[2] == group), key=lambda r: -entext.width(r[4], pages.MACROS))[:count]


def message_pages(rows_):
    """Line addresses of every page the EXE's message boxes can show: its pointer arrays, cut at the zeros."""
    exe = disc.read('SLPS_201.87')
    group = {at: g for _, at, g, _, _ in rows_}
    known = {int(s['addr'], 16) for _, doc in insert.scripts() if doc['source'] == 'SLPS_201.87' for s in doc['strings']}
    out = []
    for addr, size, kind, _ in elfsym.symbols(exe):
        if kind != 1 or not 4 <= size <= 0x200 or not 0x2ac000 <= addr < 0x2cc000:
            continue
        words = struct.unpack_from(f'<{size // 4}I', exe, addr - 0xfff80)
        if not all(w == 0 or w in known for w in words) or not any(group.get(w) in BOXED for w in words):
            continue
        page = []
        for w in (*words, 0):
            if w:
                page.append(w)
            elif page:
                if page not in out:
                    out.append(page)
                page = []
    return out


def frames(folder):
    return [(p.stem, p) for p in sorted(folder.glob('*.png')) if p.stem not in ('final',)]


def lit_plates(shots):
    """Of each backdrop a run fades in and out, the picture with the most glowing letters where the name plate is."""
    parts, part = [], []
    for name, path in shots:
        image = Image.open(path).convert('RGB').resize((597, 448))
        if sum(image.convert('L').resize((40, 30)).tobytes()) / 1200 < 3:
            parts.append(part)
            part = []
        elif int(name[1:]) > 400:  # before: the name entry of the warm state
            pixels = list(image.crop((150, 215, 450, 275)).getdata())
            orange = sum(1 for r, g, b in pixels if r > 200 and b < 130 and g > 60)
            blue = sum(1 for r, g, b in pixels if b > 200 and r < 130 and g > 60)
            part.append((orange, blue, name))
    parts.append(part)
    # one plate glows blue; blue counts only without orange letters, as some skies are blue
    return [max(p, key=lambda f: f[max(p)[0] < 60])[2] for p in parts if len(p) > 3]


class Tour:
    def __init__(self, jp):
        self.jp = jp
        self.lang = 'jp' if jp else 'en'
        self.image = ROOT / ('rom/Black-Matrix II (Japan).cue' if jp else 'build/black_matrix_ii_en.cue')
        self.runs, self.sheets = QA / 'runs' / self.lang, QA / ('tour_jp' if jp else 'tour')
        self.cover = [] if jp else ['tools/debug/cover.lua']
        self.rows = text_rows()

    def state(self, scene):
        return self.runs.relative_to(ROOT) / 'scenes' / scene / 'scene.p2s'  # no drive colon: walk.py splits at the first

    def forced(self, name, spec, every, count, scripts=(), variables=()):
        code = force.run(self.image, self.warm, self.runs / name, spec, every, count, (*self.cover, *scripts),
                         ('IDLE=99999', *variables))
        return code == 0

    def walked(self, name, spec, scripts=(), variables=()):
        extra = []
        for s in (*self.cover, *scripts):
            extra += ['--script', s]
        for v in variables:
            extra += ['--var', v]
        return 'exit 0' in walk.walk(self.image, self.runs, extra, f'{name}={spec}')

    def boot(self):
        """Cold boot: logos, title, its menu, the load and config screens reached from it, the difficulty choice."""
        route = '1950 -;6 start;200 -;6 down;60 -;6 circle;300 -;6 cross;200 -;6 down;60 -;6 circle;300 -;6 cross;200 -;' \
                '6 up;40 -;6 up;40 -;6 circle;300 -;6 down;60 -'
        cmd = [*warm.EMU, str(self.image), '--out', str(self.runs / 'boot'), '--route-str', route, '--frames', '3900',
               '--shot-every', '100']
        return force.run_cmd(cmd, self.runs / 'boot.log', 300) == 0

    def warped(self, name, scene, count, script, variables, extra=()):
        """The scene, watched from the warp on, with one more Lua script."""
        out = self.runs / name
        for old in out.glob('*.png'):
            old.unlink()
        cmd = [*warm.EMU, str(self.image), '--out', str(out), '--state-in', str(self.warm), '--frames', str(count),
               '--script', warm.WARP, '--script', script, *extra]
        for v in (f"SCENE='{scene}'", 'WARM=1', 'VIEW=1', *variables):
            cmd += ['--var', v]
        return force.run_cmd(cmd, self.runs / f'{name}.log', 300) == 0

    def card(self, title, cond):
        return self.warped(f'card_{title:02d}', 'script:313:battle:100', 1800, 'tools/debug/card.lua',
                           [f'TITLE={title}', f'COND={cond}'])

    def party(self, name='full', then='0a/25 0;0a/28', every=200, count=1000, scripts=()):
        """The fullest party, then the camp or other ops."""
        names = [('Ｗ' * 6).encode('cp932')]
        units = {en: (i, 0, group, jp, en) for i, group, jp, en in lint_text.records() if group == 'char_base' and en}
        for r in widest(units.values(), 'char_base', 12):
            names.append(r[3].encode('cp932') if self.jp else self.built_names()[r[4]])
        gear = {g: [int(r[0].split(':')[1].split('.')[0]) for r in widest(self.rows, f'{g}_name', 13)]
                for g in ('weapon', 'armor', 'accessory')}
        join = ''.join(f'0a/17 {i} 1;' for i in range(13))
        return self.forced(name, f'09/55;09/43;0a/23 6;0a/27 7;{join}{then}', every, count, ['tools/debug/stress.lua', *scripts],
                           ['GIVE=600', f'NAMES={lua(names)}', f'WEAPONS={lua(gear["weapon"])}',
                            f'ARMORS={lua(gear["armor"])}', f'ACCESSORIES={lua(gear["accessory"])}'])

    def jobs(self):
        """group -> [(run, function)]; `prepare` comes first, the others in any order."""
        plates, titles = rows('places.tsv'), [n - 51 for n in rows('titles.tsv')]
        full = self.runs.relative_to(ROOT) / 'full/end.p2s'
        jobs = {
            'plates': [(f'plates_{i:02d}', lambda p=plates[i:i + 6], i=i: self.forced(
                f'plates_{i:02d}', ';'.join(PLATE.format(n) for n in p), 6, 520 + 190 * len(p)))
                for i in range(0, len(plates), 6)],
            'cards': [(f'card_{t:02d}', lambda t=t, k=k: self.card(t, k % 4)) for k, t in enumerate(titles)],
            'endings': [
                ('boot', self.boot),
                ('credits', lambda: self.forced('credits', '09/43;09/08;09/0c;16;09/04 1;0a/46', 150, 15000)),
                ('report', lambda: self.forced('report', '09/43;0a/46', 60, 1000)),
                ('places', lambda: self.warped('places', 'WMAP', 4000, 'tools/debug/poke.lua', ['WORLD=200'],
                                               ['--shot-every', '40'])),
                *[(f'warning_{i}', lambda i=i, step=step: self.forced(f'warning_{i}', '0a/1f', 100, 900, ['tools/debug/poke.lua'],
                                                                      [f'WARNING={step}']))
                  for i, step in enumerate((0x46, 0x50, 0x5a, 0x6e))],
                ('levelup', lambda: self.party('levelup', '0a/2a', 60, 3000, ['tools/debug/mash.lua'])),
                ('over', lambda: self.walked('over', f'{self.state("battle")}: select-10 select+400 circle+200 circle circle',
                                             ['tools/debug/poke.lua'], ['LOSE=20'])),
            ],
            'menus': [(n, lambda n=n, w=w: self.walked(n, f'{self.state(w.split(":")[0])}:{w.split(":")[1]}'))
                      for n, w in WALKS.items()],
            'pokes': [(n, lambda n=n, w=w, v=v: self.walked(n, f'{self.state(w.split(":")[0])}:{w.split(":")[1]}',
                                                            ['tools/debug/poke.lua'], [*v, self.copies()]))
                      for n, (w, v) in POKES.items()]
                     + [(f'spell_{n}', lambda n=n: self.walked(f'spell_{n}', f'{full}: down-30*3 circle-200 square+60',
                                                               ['tools/debug/poke.lua'], [f'SPELL={n}', self.copies()]))
                        for n in range(28, 54)],
            'full': [(n, lambda n=n, w=w: self.walked(n, f'{full}: {w}')) for n, w in FULL.items()],
        }
        if not self.jp:
            pages_ = message_pages(self.rows)
            jobs['messages'] = [(f'messages_{i}', lambda i=i: self.walked(
                f'messages_{i}', f'{self.state("camp_items")}: select+10 ' + 'select-80*40', ['tools/debug/messages.lua'],
                [f'PAGES={lua(pages_[i::4])}'])) for i in range(4)]
            jobs['units'] = [('units', lambda: self.walked('units', f'{full}: select-4800',
                                                           ['tools/debug/names.lua'], [f'PAGES={lua(self.unit_names())}']))]
        return jobs

    def unit_names(self):
        """Every different unit name of the battle scripts, 11 a page (the rows the unit list shows)."""
        names = sorted({en for _, group, _, en in lint_text.records() if group in ('char_base', 'char_rename')})
        self.names = [names[i:i + 11] for i in range(0, len(names), 11)]
        return [[self.built_names()[n] for n in page] for page in self.names]

    @functools.cache
    def built_names(self):
        """{name: its bytes in the built battle scripts} (the letter of "Soldier A" is a map letter, long names a reference)"""
        blob = disc.read('SCENARIO.DAT', self.image.with_suffix('.bin'))
        entries = dat.parse(blob)
        names = {i: en for i, group, _, en in lint_text.records() if group == 'char_base'}
        out = {en: entext.encode(en) for _, group, _, en in lint_text.records() if group == 'char_rename'}
        for row in (ROOT / 'build/strings.tsv').read_text('utf-8').splitlines():  # sweep.py
            sid, at = row.split('\t')
            if (name := names.get(sid.split('@')[0])) is not None:
                script, offset = divmod(int(at, 16), 1 << 20)
                start = entries[script][0] + offset + 4  # after the op
                out[name] = blob[start:blob.index(b'\0\0', start)]
        return out

    def copies(self):
        """cover.lua's variable for the text the game puts together before it draws it."""
        path = QA / 'runs/copies.txt'
        lines = [f'{at:x} {entext.encode(en).hex()}\n' for _, at, group, _, en in self.rows
                 if group in ('save_point', 'range', 'skill_need')]
        path.write_text(''.join(lines), 'utf-8')
        return f"COPIES='{path.as_posix()}'"

    def cover_names(self):
        """The names units.log saw drawn, as TEXT lines of every place of the battle scripts that holds them."""
        out = QA / 'cover/units'
        out.mkdir(parents=True, exist_ok=True)
        table = (ROOT / 'build/strings.tsv').read_text('utf-8')  # sweep.py
        (out / 'strings.tsv').write_text(table, 'utf-8')
        seen = {self.names[int(page) - 1][int(row) - 1] for page, row in
                re.findall(r'NAME (\d+) (\d+)', (self.runs / 'units/log.txt').read_text('utf-8'))}
        named = {i for i, group, _, en in lint_text.records() if group in ('char_base', 'char_rename') and en in seen}
        lines = [f'TEXT {at}\n' for sid, at in (r.split('\t') for r in table.splitlines()) if sid.split('@')[0] in named]
        (out / 'log.txt').write_text(''.join(lines), 'utf-8')

    def prepare(self):
        os.chdir(ROOT)
        self.warm = warm.base(self.image, QA)
        scenes = [s for s in SCENES if not self.state(s).is_file()
                  or self.state(s).stat().st_mtime < self.warm.stat().st_mtime]
        ok = True
        if scenes:
            ok = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'tools/debug/warm.py'), str(self.image),
                                 str(self.runs / 'scenes'), *scenes], cwd=ROOT).returncode == 0
        return self.party() and ok

    def pick(self, group, run):
        shots = frames(self.runs / run)
        if group == 'plates':
            return lit_plates(shots)
        if group == 'cards':
            return [n for n, _ in shots if n.endswith(('_200', '_380'))]
        if group == 'endings':
            return [n for n, _ in sheets.steady([(n, Image.open(p).convert('RGB')) for n, p in shots])]
        only = {'messages': 'msg', 'units': 'names'}.get(group, '')
        return [n for n, _ in shots if n.startswith(only)]

    def sheet(self, group, runs):
        """The group's sheets; the English run chooses the pictures, the Japanese one shows the same ones."""
        chosen = QA / 'runs/picks.json'
        picks = json.loads(chosen.read_text('utf-8')) if chosen.is_file() else {}
        cells = []
        for run in runs:
            if not self.jp:
                picks[run] = self.pick(group, run)
            for name in picks[run]:
                shot = self.runs / run / f'{name}.png'
                cells.append((f'{run} {name}', Image.open(shot).convert('RGB') if shot.is_file()
                              else Image.new('RGB', (597, 448))))
        chosen.write_text(json.dumps(picks), 'utf-8')
        for old in self.sheets.glob(f'{group}_[0-9][0-9].png'):
            old.unlink()
        return sheets.pack(cells, self.sheets / group)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--jp', action='store_true')
    ap.add_argument('--only', help='groups, comma separated')
    ap.add_argument('--jobs', type=int, default=8)
    a = ap.parse_args()
    tour = Tour(a.jp)
    tour.runs.mkdir(parents=True, exist_ok=True)
    if not tour.prepare():
        print('the states failed')
        return 1
    groups = {g: j for g, j in tour.jobs().items() if not a.only or g in a.only.split(',')}
    with ThreadPoolExecutor(a.jobs) as pool:
        done = dict(pool.map(lambda job: (job[0], job[1]()), [j for jobs in groups.values() for j in jobs]))
    bad = [run for run, ok in done.items() if not ok or not frames(tour.runs / run)]
    for group, jobs in groups.items():
        print(group, len(jobs), 'runs', len(tour.sheet(group, [run for run, _ in jobs])), 'sheets')
    if not a.jp:
        cover = QA / 'cover/tour'
        cover.mkdir(parents=True, exist_ok=True)
        table = ''.join(f'{i}\t{at:x}\n' for i, at, *_ in tour.rows)
        for path in (ROOT / 'build/strings_ui.tsv', cover / 'strings.tsv'):
            path.write_text(table, 'utf-8')
        if done.get('units'):
            tour.cover_names()
        for run in done:
            (cover / run).mkdir(exist_ok=True)
            if (tour.runs / run / 'log.txt').is_file():
                shutil.copyfile(tour.runs / run / 'log.txt', cover / run / 'log.txt')
    print('failed:' if bad else 'every run finished', *bad)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
