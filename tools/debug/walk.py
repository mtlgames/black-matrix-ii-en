"""Press buttons from saved states and shoot after every press: one emulator run per walk, all walks at once, one sheet.

`python -X utf8 tools/debug/walk.py IMAGE.cue OUTDIR "NAME=STATE.p2s: circle down circle+90 ..." ["NAME2=..."]`
press+N waits N frames before the shot (default 80), press-N waits without a shot, press*K is K presses. OUTDIR/NAME/ gets fNNNNNN.png per press and end.p2s; OUTDIR/NAME.png
is that walk's sheet, first tile = the first press. States come from warm.py or an earlier walk's end.p2s (same build).
"""
import argparse
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / 'tools'))

from skill import SKILL  # noqa: E402

RUN = [sys.executable, '-X', 'utf8']


def walk(image, out, extra, spec):
    head, presses = spec.split(':', 1)
    name, state = head.split('=')
    route, shots, at = ['10 -'], [], 10
    for press in presses.split():
        key, sign, wait, times = re.fullmatch(r'(\w+)(?:([+-])(\d+))?(?:\*(\d+))?', press).groups()
        wait = int(wait or 80)
        for _ in range(int(times or 1)):
            route += [f'6 {key}', f'{wait} -']
            at += 6 + wait
            if sign != '-':
                shots.append(at - 2)
    dest = out / name
    for old in dest.glob('*.png'):
        old.unlink()
    card = Path(state).parent / 'memcard1.ps2'  # the card isn't in the state: start from the one it was made with
    if card.is_file():
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(card, dest / card.name)
    run = subprocess.run(
        [*RUN, str(Path(SKILL) / 'scripts/emu.py'), str(image), '--out', str(dest), '--state-in', state,
         '--state-out', str(dest / 'end.p2s'), '--route-str', ';'.join(route), '--frames', str(at),
         '--shots', ','.join(map(str, shots)), *extra], cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
    tiles = sorted(dest.glob('f*.png'))
    if tiles:
        subprocess.run([*RUN, str(Path(SKILL) / 'scripts/sheet.py'), *map(str, tiles), '--div', '1', '--cols', '2', '--max', '6',
                        '--out', str(out / f'{name}.png')], cwd=ROOT, capture_output=True)
    return f'{name}: exit {run.returncode}, {len(tiles)} shots' + ('' if tiles else '\n' + run.stdout[-300:] + run.stderr[-300:])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('image', type=Path)
    ap.add_argument('out', type=Path)
    ap.add_argument('walks', nargs='+')
    ap.add_argument('--script', help='extra Lua for every walk, e.g. a poke')
    ap.add_argument('--var', action='append', default=[])
    a = ap.parse_args()
    extra = ['--script', a.script] if a.script else []
    for v in a.var:
        extra += ['--var', v]
    with ThreadPoolExecutor(6) as pool:
        for line in pool.map(lambda w: walk(a.image, a.out, extra, w), a.walks):
            print(line)


if __name__ == '__main__':
    main()
