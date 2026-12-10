"""Site snapshot copies, ownership and failure recovery without Docker."""
import errno
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, call, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workbench"))
import cli


class SnapshotReflinksTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.site = self.root / "site"
        self.site.mkdir()
        self.source = self.site / "global.php"
        self.source.write_bytes(b"fixture")
        self.destination = self.root / "copied.php"

    def test_clone_preserves_file_contents_metadata_and_independent_writes(self):
        def clone(destination, _, source):
            os.write(destination, os.read(source, 4096))

        fake_fcntl = SimpleNamespace(ioctl=Mock(side_effect=clone))
        with (
            patch.object(cli.sys, "platform", "linux"),
            patch.dict(sys.modules, {"fcntl": fake_fcntl}),
            patch.object(cli.shutil, "copy2", side_effect=AssertionError("unexpected physical copy")),
        ):
            cli.copy_snapshot_file(self.source, self.destination)

        fake_fcntl.ioctl.assert_called_once()
        self.assertEqual(self.source.stat().st_mtime_ns, self.destination.stat().st_mtime_ns)
        self.assertEqual(self.source.read_bytes(), self.destination.read_bytes())
        self.source.write_bytes(b"changed")
        self.assertEqual(self.destination.read_bytes(), b"fixture")

    def test_unsupported_clone_falls_back_to_copy(self):
        fake_fcntl = SimpleNamespace(ioctl=Mock(side_effect=OSError(errno.EOPNOTSUPP, "unsupported")))
        with patch.object(cli.sys, "platform", "linux"), patch.dict(sys.modules, {"fcntl": fake_fcntl}):
            cli.copy_snapshot_file(self.source, self.destination)
        fake_fcntl.ioctl.assert_called_once()
        self.assertEqual(self.destination.read_bytes(), b"fixture")

    def test_non_linux_uses_existing_copy(self):
        with patch.object(cli.sys, "platform", "darwin"):
            cli.copy_snapshot_file(self.source, self.destination)
        self.assertEqual(self.destination.read_bytes(), b"fixture")

    def test_real_io_error_is_not_retried_as_copy(self):
        fake_fcntl = SimpleNamespace(ioctl=Mock(side_effect=OSError(errno.EIO, "io")))
        with (
            patch.object(cli.sys, "platform", "linux"),
            patch.dict(sys.modules, {"fcntl": fake_fcntl}),
            patch.object(cli.shutil, "copy2") as copy,
        ):
            with self.assertRaises(OSError) as raised:
                cli.copy_snapshot_file(self.source, self.destination)
            self.assertEqual(raised.exception.errno, errno.EIO)
            copy.assert_not_called()

    def snapshot_context(self):
        cfg = {"suite_version": "6.2", "php_version": "8.4"}
        patches = (
            patch.object(cli, "read_project", return_value=(cfg, self.root, self.root / "secret")),
            patch.object(cli, "project_status", return_value={"files_available": True, "running": True}),
            patch.object(cli, "action"),
            patch.object(cli, "compose", return_value=SimpleNamespace(returncode=0, stdout="sample dump", stderr="")),
        )
        return [self.enter_patch(manager) for manager in patches]

    def enter_patch(self, manager):
        self.addCleanup(manager.stop)
        return manager.start()

    def test_site_snapshot_excludes_managed_helpers_and_has_verified_hashes(self):
        self.snapshot_context()
        for filename in ("wsc-local-acp-test.php", "wsc-recovery-auth.php", "wsc-local-check.html"):
            (self.site / filename).write_text("exclude me", encoding="utf-8")
        snapshot = cli.snapshot("test")
        self.assertEqual([path.name for path in (snapshot / "site").iterdir()], ["global.php"])
        manifest = json.loads((snapshot / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["files_sha256"], cli.tree_hash(snapshot / "site"))
        self.assertEqual(manifest["database_sha256"], cli.file_hash(snapshot / "database.sql"))
        self.source.write_bytes(b"changed")
        self.assertEqual((snapshot / "site/global.php").read_bytes(), b"fixture")

    def test_failed_copy_removes_only_its_incomplete_snapshot_and_restarts(self):
        _, _, action, _ = self.snapshot_context()
        prior = self.root / "snapshots/previous"
        prior.mkdir(parents=True)
        (prior / "manifest.json").write_text("preserved", encoding="utf-8")
        with patch.object(cli, "copy_snapshot_file", side_effect=OSError(errno.ENOSPC, "full")):
            with self.assertRaises(shutil.Error):
                cli.snapshot("test")
        self.assertEqual(list((self.root / "snapshots").iterdir()), [prior])
        self.assertEqual((prior / "manifest.json").read_text(encoding="utf-8"), "preserved")
        self.assertEqual(action.call_args_list, [call("test", "stop", "stop", "--timeout", "60"),
                                                call("test", "start", "up", "-d")])

    def test_same_timestamp_cannot_remove_or_overwrite_a_prior_artifact(self):
        self.snapshot_context()
        fixed = cli.datetime(2026, 12, 10, 12, 0, 0, tzinfo=cli.timezone.utc)
        with patch.object(cli, "datetime") as clock:
            clock.now.return_value = fixed
            for export in (False, True):
                with self.subTest(export=export):
                    target = (self.root / "exports/test-20261210_120000.tar.gz" if export
                              else self.root / "snapshots/20261210_120000/manifest.json")
                    target.parent.mkdir(parents=True)
                    target.write_bytes(b"previous")
                    with patch.object(cli, "redact_export_database_config"):
                        with self.assertRaises(FileExistsError):
                            cli.snapshot("test", export=export)
                    self.assertEqual(target.read_bytes(), b"previous")
