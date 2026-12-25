"""Warp to several scenes of one build at once, from a shared state just before the warp (about 5x faster than booting).

`python -X utf8 tools/debug/warm.py IMAGE.cue OUTDIR SCENE [SCENE ...] [--jobs 6] [--var N=V] [--script X.lua]`
SCENE = a name from scenes.tsv, or script:<id>. OUTDIR/<scene>/final.png is the shot, scene.p2s the state (for play.py).
The shared state is made once per build (OUTDIR/../warm-<image>.p2s, remade when the image is newer).
For looking around only: the release checks boot cold (tools/debug/check.py).
"""
import argparse
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / 'tools'))

from skill import SKILL  # noqa: E402

EMU = [sys.executable, '-X', 'utf8', str(Path(SKILL) / 'scripts/emu.py')]
WARP = 'tools/debug/warp.lua'


def base(image, folder):
    """The state just before the warp, for this build; made when it is missing or older than the image."""
    state = folder / f'warm-{image.stem}.p2s'
    if not state.is_file() or state.stat().st_mtime < image.with_suffix('.bin').stat().st_mtime:
        subprocess.run([*EMU, str(image), '--out', str(folder / 'warm'), '--script', WARP, '--var', "SCENE='A04BX'",
                        '--frames', '2900', '--state-out', str(state)], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)
    return state


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('image', type=Path)
    ap.add_argument('out', type=Path)
    ap.add_argument('scenes', nargs='+')
    ap.add_argument('--jobs', type=int, default=6)
    ap.add_argument('--frames', default='5000')
    ap.add_argument('--var', action='append', default=[])
    ap.add_argument('--script', action='append', default=[])
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    state = base(a.image, a.out.parent)

    def go(scene):
        out = a.out / scene.replace(':', '_')
        cmd = [*EMU, str(a.image), '--out', str(out), '--state-in', str(state), '--state-out', str(out / 'scene.p2s'),
               '--frames', a.frames, '--script', WARP, '--var', f"SCENE='{scene}'", '--var', 'WARM=1']
        for s in a.script:
            cmd += ['--script', s]
        for v in a.var:
            cmd += ['--var', v]
        run = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding='utf-8')
        log = (out / 'log.txt').read_text('utf-8', 'replace') if (out / 'log.txt').is_file() else ''
        return scene, 'SCENE_OK' in log, run.returncode

    with ThreadPoolExecutor(a.jobs) as pool:
        results = list(pool.map(go, a.scenes))
    for scene, ok, code in results:
        print(f"{'ok  ' if ok else 'MISS'} {scene} exit {code}")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == '__main__':
    sys.exit(main())
