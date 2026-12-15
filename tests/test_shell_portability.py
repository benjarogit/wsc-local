"""Regression tests for local shell helpers under pipefail."""
import os
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@unittest.skipUnless(os.name == "posix" and shutil.which("bash"), "requires Bash")
class ShellPortabilityTests(unittest.TestCase):
    def test_container_listing_consumes_output_and_keeps_producer_status(self):
        for helper in ("container_exists", "container_running"):
            for name, status, expected in (("web", 0, 0), ("web2", 0, 1), ("web", 9, 9)):
                with self.subTest(helper=helper, name=name, status=status):
                    result = subprocess.run(
                        ["bash", "-c", """
                            source scripts/lib.sh
                            docker() {
                                printf 'web\\n'
                                printf 'other-%s\\n' {1..30000}
                                return "$producer_status"
                            }
                            producer_status=$3
                            "$1" "$2"
                        """, "test", helper, name, str(status)],
                        cwd=ROOT, capture_output=True, timeout=15,
                    )
                    self.assertEqual(result.returncode, expected, result.stderr)
                    self.assertEqual(result.stdout, b"")

    @unittest.skipUnless(shutil.which("unzip"), "requires unzip")
    def test_setup_archive_layouts_keep_nested_and_hidden_files(self):
        for prefix in ("", "upload/", "suite/"):
            with self.subTest(prefix=prefix), tempfile.TemporaryDirectory() as work:
                root = Path(work)
                scripts = root / "scripts"
                scripts.mkdir()
                for name in ("download-woltlab.sh", "lib.sh"):
                    shutil.copyfile(ROOT / "scripts" / name, scripts / name)
                with zipfile.ZipFile(root / "test.zip", "w") as archive:
                    archive.writestr(prefix + "install.php", "test")
                    archive.writestr(prefix + "assets/.hidden", "nested")
                stub = scripts / "docker"
                stub.write_text("#!/bin/sh\nexit 1\n")
                stub.chmod(0o755)
                subprocess.run(
                    ["bash", "scripts/download-woltlab.sh", "--zip", "test.zip"],
                    env={**os.environ, "PATH": str(scripts) + os.pathsep + os.environ["PATH"]},
                    cwd=root, check=True, capture_output=True, timeout=15,
                )
                self.assertEqual((root / "woltlab/assets/.hidden").read_text(), "nested")
