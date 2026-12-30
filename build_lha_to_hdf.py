#!/usr/bin/env python3
"""Build lha2hdf for the current operating system using PyInstaller."""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir", type=Path, default=Path.cwd() / "dist",
        help="directory for the finished app (default: ./dist)",
    )
    args = parser.parse_args()
    script = Path(__file__).resolve().with_name("lha_to_hdf_standalone.py")
    if not script.is_file():
        parser.error("put this builder beside lha_to_hdf_standalone.py")
    output = args.output_dir.expanduser().absolute()
    name = "lha2hdf.app" if sys.platform == "darwin" else (
        "lha2hdf.exe" if os.name == "nt" else "lha2hdf"
    )
    if (output / name).exists():
        parser.error(f"output already exists: {output / name}")
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="lha-to-hdf-build-") as tmp:
        work = Path(tmp)
        vendor = work / "sources"
        # PyInstaller must see the embedded modules to collect their runtime dependencies.
        subprocess.run(
            [sys.executable, str(script), "--extract-sources", str(vendor)],
            check=True,
        )
        command = [
            sys.executable, "-m", "PyInstaller", "--clean",
            "--name", "lha2hdf",
            "--onedir" if sys.platform == "darwin" else "--onefile",
            "--windowed" if sys.platform == "darwin" else "--console",
            "--paths", str(vendor),
            "--hidden-import", "amitools.tools.xdftool",
            "--hidden-import", "pylzh",
            "--distpath", str(output),
            "--workpath", str(work / "build"),
            "--specpath", str(work),
            str(script),
        ]
        subprocess.run(command, check=True)
    print(f"\nBuilt {output / name}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Build failed: {error}", file=sys.stderr)
        sys.exit(1)
