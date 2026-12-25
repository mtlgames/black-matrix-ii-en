"""build.py: unpack and rebuild Black/Matrix II (SLPS-20187) with mkpsxiso.

`python -X utf8 tools/build.py` -> build/black_matrix_ii_en.bin + .cue
Checks rom.sha1 first. `--text marker|ruler` make the test builds; `--text jp` rebuilds the original byte for byte.
"""
import argparse
import functools
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "tools") not in sys.path:
    sys.path.append(str(ROOT / "tools"))

import check_rom  # noqa: E402
import dat  # noqa: E402
import gfx  # noqa: E402
import insert  # noqa: E402

ORIG_BIN = ROOT / "rom" / "Black-Matrix II (Japan).bin"
MKPSXISO_DIR = ROOT / "tools" / "mkpsxiso" / "mkpsxiso-2.30-win64"
EXE_SUFFIX = ".exe" if os.name == "nt" else ""
DUMPSXISO = MKPSXISO_DIR / f"dumpsxiso{EXE_SUFFIX}"
MKPSXISO = MKPSXISO_DIR / f"mkpsxiso{EXE_SUFFIX}"
DEFAULT_OUT = ROOT / "build"
DEFAULT_NAME = "black_matrix_ii_en"
DAT_ARCHIVES = ("SCENARIO", "SYSTEM", "BATTLE", "EVENT", "SOUND", "PCM")


def _tool(path, fallback):
    if path.is_file():
        return str(path)
    return fallback


def repack_archives(files_dir):
    """Recursively unpack and repack every .DAT archive in files_dir."""
    for name in DAT_ARCHIVES:
        path = files_dir / f"{name}.DAT"
        path.write_bytes(dat.repack(path.read_bytes()))


def build(out_dir=DEFAULT_OUT, name=DEFAULT_NAME, patch_fn=None, repack_dats=False):
    """Rebuild the disc image from the verified original dump into out_dir/name.{bin,cue}."""
    check_rom.check()
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_bin = out_dir / f"{name}.bin"
    out_cue = out_dir / f"{name}.cue"
    dumpsxiso = _tool(DUMPSXISO, "dumpsxiso")
    mkpsxiso = _tool(MKPSXISO, "mkpsxiso")

    with tempfile.TemporaryDirectory(prefix="bm2_build_", dir=out_dir) as tmp:
        stage = Path(tmp)
        files_dir = stage / "files"
        layout_xml = stage / "layout.xml"
        subprocess.run(
            [dumpsxiso, "-q", "-x", str(files_dir), "-s", str(layout_xml), str(ORIG_BIN)],
            check=True,
        )
        if repack_dats:
            repack_archives(files_dir)
        if patch_fn is not None:
            patch_fn(files_dir)
        subprocess.run(
            [mkpsxiso, "-q", "-y", "-o", str(out_bin), "-c", str(out_cue), str(layout_xml)],
            check=True,
        )
    return out_bin, out_cue


def english(files_dir):
    insert.apply(files_dir)
    gfx.apply(files_dir)


def main():
    ap =argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT, help="output directory (default: build/)")
    ap.add_argument("--name", default=DEFAULT_NAME, help="output base name (default: black_matrix_ii_en)")
    ap.add_argument("--repack-dats", action="store_true", help="recursively unpack and repack all .DAT archives")
    ap.add_argument("--text", choices=("en", "marker", "ruler", "torture", "jp"), default="en",
                    help="what to insert (tools/insert.py); jp = the untouched disc")
    args = ap.parse_args()
    patch_fn = {"jp": None, "en": english}.get(args.text, functools.partial(insert.apply, mode=args.text))
    out_bin, out_cue = build(out_dir=args.out_dir, name=args.name, patch_fn=patch_fn, repack_dats=args.repack_dats)
    print(f"built {out_bin} + {out_cue}")


if __name__ == "__main__":
    main()
