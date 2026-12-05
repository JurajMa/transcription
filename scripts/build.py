#!/usr/bin/env python3
"""Build the Windows desktop application with PyInstaller."""

from __future__ import annotations

import platform
import subprocess
import sys
from pathlib import Path


def main() -> None:
    """Require Windows and FFmpeg, then build using this Python interpreter."""
    if platform.system() != "Windows":
        raise SystemExit("Desktop builds require Windows.")

    spec_file = "build_windows.spec"
    project_root = Path(__file__).parent.parent
    spec_path = project_root / spec_file
    if not spec_path.exists():
        print(f"Error: Spec file not found: {spec_path}", file=sys.stderr)
        sys.exit(1)

    ffmpeg_path = project_root / "ffmpeg.exe"
    if not ffmpeg_path.exists():
        raise SystemExit(f"Place ffmpeg.exe in the project root: {project_root}")

    # Check that PyInstaller is installed
    try:
        subprocess.run(
            [sys.executable, "-m", "PyInstaller", "--version"],
            capture_output=True,
            check=True,
        )
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Error: PyInstaller is not installed.", file=sys.stderr)
        print("Install build deps with: python -m pip install -r requirements-build.txt", file=sys.stderr)
        sys.exit(1)

    # Run PyInstaller
    print("Building for Windows...")
    print(f"Using spec file: {spec_file}")
    try:
        subprocess.run(
            [sys.executable, "-m", "PyInstaller", "--noconfirm", spec_file],
            cwd=project_root,
            check=True,
        )
    except subprocess.CalledProcessError as e:
        print(f"\nError: Build failed with exit code {e.returncode}", file=sys.stderr)
        sys.exit(1)

    output_dir = project_root / "dist" / "TranscriptionStudio"
    print(f"Build complete: {output_dir / 'TranscriptionStudio.exe'}")
    print("Distribute the entire folder, or compile installer.iss with Inno Setup 6.")


if __name__ == '__main__':
    main()

