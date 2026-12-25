"""Run a skill script without $SKILL, in any shell: python -X utf8 tools/sk.py emu.py ARGS..."""
import subprocess
import sys
from pathlib import Path

from skill import SCRIPTS

if len(sys.argv) < 2:
    sys.exit(__doc__)
sys.exit(subprocess.run([sys.executable, "-X", "utf8", str(Path(SCRIPTS) / sys.argv[1]), *sys.argv[2:]]).returncode)
