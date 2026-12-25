"""Phase 2 check: every scene in scenes.tsv from a cold boot, and edited saves load through the game's Load menu.

`python -X utf8 tools/debug/check.py [--rom IMAGE.cue] [--jobs 8]`
Makes the saves first (the game writes one from the camp menu, save.py edits a copy). States and proof shots:
work/states/. Exit 1 on any miss.
"""
import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.append(str(ROOT / 'tools'))

from skill import SKILL  # noqa: E402

LEVEL_IN_RAM = '0x3625a6=05'  # StatUnit's first unit, +0x16: level 5 once a save is loaded


def run(*args):
    subprocess.run([sys.executable, '-X', 'utf8', *map(str, args)], cwd=ROOT, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rom', default='rom/Black-Matrix II (Japan).cue')
    ap.add_argument('--jobs', default='8')
    a = ap.parse_args()
    emu, saves = Path(SKILL) / 'scripts', ROOT / 'work/saves'
    saves.mkdir(parents=True, exist_ok=True)
    out = ROOT / 'work/qa/mksave'
    card = out / 'memcard1.ps2'
    card.unlink(missing_ok=True)
    run(emu / 'emu.py', a.rom, '--out', out, '--script', 'tools/debug/warp.lua', '--script', 'tools/debug/mksave.lua',
        '--var', "SCENE='camp_save'", '--var', 'VIEW=1', '--frames', '6500')
    shutil.copyfile(card, saves / 'base.ps2')
    run('tools/debug/save.py', saves / 'base.ps2', saves / 'stress_name.ps2', '--name', 'Ｗ' * 6)
    steps = (ROOT / 'tools/debug/load.txt').read_text('utf-8').splitlines()
    route = ';'.join(s for s in steps if s and not s.startswith('#'))
    run(emu / 'scene_states.py', 'regen', 'tools/debug/scenes.tsv', '--rom', a.rom, '--warp', 'tools/debug/warp.lua',
        '--out', 'work/states', '--frames', '12000', '--jobs', a.jobs, '--sav-cases', 'work/saves/*.ps2',
        '--sav-route', route, '--sav-flag', LEVEL_IN_RAM)


if __name__ == '__main__':
    try:
        main()
    except subprocess.CalledProcessError as e:
        sys.exit(e.returncode)
