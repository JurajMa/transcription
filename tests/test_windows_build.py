import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import desktop
from scripts import build


class WindowsBuildTests(unittest.TestCase):
    def test_unsupported_platforms_cannot_build(self):
        for system in ['Darwin', 'Linux']:
            with self.subTest(system=system), patch.object(build.platform, 'system', return_value=system), patch.object(build.subprocess, 'run') as run:
                with self.assertRaisesRegex(SystemExit, 'require Windows'):
                    build.main()
                run.assert_not_called()

    def test_unsupported_desktop_stops_before_starting_resources(self):
        with patch.object(desktop.sys, 'platform', 'darwin'), patch.object(desktop, '_get_base_dir') as base:
            with self.assertRaisesRegex(SystemExit, 'Windows only'):
                desktop.main()
            base.assert_not_called()

    def test_missing_ffmpeg_cannot_produce_incomplete_build(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'build_windows.spec').touch()
            with patch.object(build, '__file__', str(root / 'scripts/build.py')), patch.object(build.platform, 'system', return_value='Windows'), patch.object(build.subprocess, 'run') as run:
                with self.assertRaisesRegex(SystemExit, 'ffmpeg.exe'):
                    build.main()
                run.assert_not_called()

    def test_windows_build_uses_current_interpreter_and_project_root(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / 'build_windows.spec').touch()
            (root / 'ffmpeg.exe').touch()
            with patch.object(build, '__file__', str(root / 'scripts/build.py')), patch.object(build.platform, 'system', return_value='Windows'), patch.object(build.subprocess, 'run') as run, contextlib.redirect_stdout(io.StringIO()):
                build.main()
                self.assertEqual(run.call_count, 2)
                run.assert_called_with(
                    [sys.executable, '-m', 'PyInstaller', '--noconfirm', 'build_windows.spec'],
                    cwd=root, check=True,
                )
