"""Phase 5 check: `python -X utf8 tools/debug/marker_check.py` (about 2 minutes, longer when the emulator slots are busy).

Width gate, then the marker and torture builds are made and booted from cold, and one scene per kind of text box is
warped to. Shots: work/qa/phase5/. Exits 1 when a build, a scene or the gate fails.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = [sys.executable, '-X', 'utf8']
SCENES = {
    'marker': ['A04BX', 'battle', 'camp_status', 'script:144:cap:300', 'script:208:choice:60', 'script:371:narr:500'],
    'torture': ['A04BX'],
}


def together(commands):
    """Run all at once; True when every one exits 0."""
    runs = [subprocess.Popen(c, cwd=ROOT) for c in commands]
    return all([run.wait() == 0 for run in runs])


def main():
    if not together([[*PY, 'tools/lint_text.py']]):
        return 1
    if not together([[*PY, 'tools/build.py', '--text', m, '--name', m, '--out-dir', 'work/build'] for m in SCENES]):
        return 1
    for m in SCENES:  # each build needs its own folder: warm.py keeps the shared boot beside it
        (ROOT / f'work/qa/phase5/{m}').mkdir(parents=True, exist_ok=True)
    ok = together([[*PY, 'tools/debug/warm.py', f'work/build/{m}.cue', f'work/qa/phase5/{m}/shots', *scenes, '--jobs', '4']
                   for m, scenes in SCENES.items()])
    print('phase 5:', 'ok' if ok else 'FAILED')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
