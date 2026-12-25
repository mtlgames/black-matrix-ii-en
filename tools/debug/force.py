"""Run any script ops of the game from a warm state: reach a screen without the scene that leads to it.

`python -X utf8 tools/debug/force.py OUTDIR "plate17=09/30 17;09/31;09/32 0;09/34 0;09/3d 0" ["name=..."] [--image X.cue]`
An op is its key in tools/psi.py plus constant arguments (all of them); `tools/debug/force.py --names` lists the ops with
the game's function names. OUTDIR/<name>/ gets a shot every --every frames and end.p2s. The ops run in event mode right
after the warp of warp.lua; circle is pressed only at text boxes (sweep.lua), or every 40 frames with --mash.
"""
import argparse
import os
import struct
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / 'tools'))

import disc  # noqa: E402
import elfsym  # noqa: E402
import psi  # noqa: E402
import warm  # noqa: E402
from skill import SKILL  # noqa: E402

sys.path.append(str(Path(SKILL) / 'scripts'))
from pool import run_cmd  # noqa: E402

TABLES = {8: (0x2b28d0, 0x2a), 9: (0x2b26d0, 0x70), 10: (0x2b2510, 0x70), None: (0x2b29b0, 0x20)}


def names():
    """Op key -> the name of the game's handler."""
    exe = disc.read('SLPS_201.87')
    funcs = {a: n for a, _, kind, n in elfsym.symbols(exe) if kind == 2}
    return {f'{op:02x}/{i:02x}' if op else f'{i:02x}': funcs[p]
            for op, (table, size) in TABLES.items() for i in range(size)
            if (p := struct.unpack_from('<I', exe, table - 0xfff80 + 4 * i)[0]) in funcs}


def script(spec):
    """'09/30 17;09/31' -> a PSI3 script that runs these ops, then loads the next script."""
    code = bytearray(b'PSI3' + bytes(12))
    for item in [*spec.split(';'), '10 29']:
        key, *args = item.split()
        op, _, sub = key.partition('/')
        signature = (psi.SUB[int(op, 16)][int(sub, 16)] if sub else psi.OPS[int(op, 16)])
        assert signature == 'E' * len(args), f'{item}: takes {signature or "nothing"}'
        code += b''.join(struct.pack('<H', int(part, 16)) for part in key.split('/'))
        for arg in args:
            code += b'\1\0'
            code += bytes(-len(code) & 3) + struct.pack('<IH', int(arg, 0) & 0xffffffff, 0)
    struct.pack_into('<I', code, 4, len(code))
    return bytes(code + bytes(-len(code) & 3))


def run(image, state, dest, spec, every, frames, scripts=(), variables=()):
    """Run the ops of `spec` from `state` (warm.base); shots, log.txt and end.p2s go to dest. Returns the exit code."""
    dest = Path(os.path.relpath(dest, ROOT))  # sweep.lua opens the blobs from the repo root
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob('*.png'):
        old.unlink()
    code = script(spec)
    (dest / 'blobs.bin').write_bytes(struct.pack('<I', len(code)) + code)
    cmd = [*warm.EMU, str(image), '--out', str(dest), '--state-in', str(state), '--state-out', str(dest / 'end.p2s'),
           '--shot-every', str(every), '--frames', str(frames), '--timeout', '1100']  # other emulators share the machine
    for s in (warm.WARP, 'tools/debug/sweep.lua', *scripts):
        cmd += ['--script', s]
    for v in ("SCENE='B01AX'", 'WARM=1', 'VIEW=1', f'BLOBS=[[{(dest / "blobs.bin").as_posix()}]]', *variables):
        cmd += ['--var', v]
    return run_cmd(cmd, dest / 'run.log', 1200)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('out', type=Path, nargs='?')
    ap.add_argument('specs', nargs='*')
    ap.add_argument('--image', type=Path, default=ROOT / 'build/black_matrix_ii_en.cue')
    ap.add_argument('--every', default='60')
    ap.add_argument('--frames', default='3000')
    ap.add_argument('--mash', action='store_true')
    ap.add_argument('--names', action='store_true')
    ap.add_argument('--script', action='append', default=[])
    ap.add_argument('--var', action='append', default=[])
    ap.add_argument('--jobs', type=int, default=6)
    a = ap.parse_args()
    if a.names:
        print('\n'.join(f'{k}\t{n}' for k, n in names().items()))
        return
    state = warm.base(a.image, ROOT / 'work/qa')

    def go(item):
        name, spec = item.split('=', 1)
        dest = a.out / name
        code = run(a.image, state, dest, spec, a.every, a.frames, a.script + ['tools/debug/mash.lua'] * a.mash, a.var)
        log = (dest / 'log.txt').read_text('utf-8', 'replace').splitlines() if (dest / 'log.txt').is_file() else []
        return f'{name}: exit {code}, {len(list(dest.glob("*.png")))} shots, {log[-2:]}'

    with ThreadPoolExecutor(a.jobs) as pool:
        for line in pool.map(go, a.specs):
            print(line, flush=True)


if __name__ == '__main__':
    main()
