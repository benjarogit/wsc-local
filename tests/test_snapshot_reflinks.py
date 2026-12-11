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
        # A sparse test file makes the rounded estimate observable without writing MiB of fixtures.
        with self.source.open("r+b") as fixture:
            fixture.truncate(1024**2 - len("sample dump"))
        with (
            patch("sys.stderr") as output,
            patch.object(cli.shutil, "disk_usage", return_value=SimpleNamespace(free=2 * 1024**2)),
            patch.object(cli.shutil, "copytree", wraps=cli.shutil.copytree) as copy,
        ):
            operations = Mock()
            operations.attach_mock(output, "output")
            operations.attach_mock(copy, "copy")
            snapshot = cli.snapshot("test")
        self.assertIn("1.0 MiB", output.write.call_args_list[0].args[0])
        self.assertIn("2.0 MiB", output.write.call_args_list[0].args[0])
        self.assertEqual(operations.mock_calls[0][0], "output.write")
        self.assertEqual([path.name for path in (snapshot / "site").iterdir()], ["global.php"])
        manifest = json.loads((snapshot / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["files_sha256"], cli.tree_hash(snapshot / "site"))
        self.assertEqual(manifest["database_sha256"], cli.file_hash(snapshot / "database.sql"))
        self.source.write_bytes(b"changed")
        with (snapshot / "site/global.php").open("rb") as saved:
            self.assertEqual(saved.read(7), b"fixture")

    def test_site_estimate_uses_copy_exclusions_at_each_depth(self):
        nested = self.site / "nested"
        nested.mkdir()
        (nested / "data.bin").write_bytes(b"include")
        (nested / "wsc-local-acp-fixture.php").write_bytes(b"ignore")
        ignored_directory = self.site / "wsc-local-acp-directory.php"
        ignored_directory.mkdir()
        (ignored_directory / "data.bin").write_bytes(b"ignore")
        ignore = shutil.ignore_patterns("wsc-local-acp-*.php")
        self.assertEqual(cli.snapshot_site_bytes(self.site, ignore), len(b"fixture") + len(b"include"))

    def test_snapshot_can_complete_when_the_space_estimate_is_unavailable(self):
        self.snapshot_context()
        with (
            patch("sys.stderr") as output,
            patch.object(cli.shutil, "disk_usage", side_effect=OSError(errno.EIO)),
        ):
            snapshot = cli.snapshot("test")
        self.assertIn("Snapshot-Speicherschätzung nicht verfügbar.", output.write.call_args_list[0].args[0])
        self.assertEqual((snapshot / "site/global.php").read_bytes(), b"fixture")
        self.assertTrue((snapshot / "manifest.json").is_file())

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

    def test_failed_restart_reports_verified_snapshot_and_preserves_its_files(self):
        _, _, action, _ = self.snapshot_context()
        action.side_effect = [None, RuntimeError("Docker startup failed")]
        with self.assertRaises(RuntimeError) as error:
            cli.snapshot("test")

        snapshot, = (self.root / "snapshots").iterdir()
        self.assertIn(f"Sicherung erstellt: {snapshot}", str(error.exception))
        self.assertIn("Projektzustand konnte nicht wiederhergestellt werden", str(error.exception))
        self.assertIn("Docker startup failed", str(error.exception))
        manifest = json.loads((snapshot / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["files_sha256"], cli.tree_hash(snapshot / "site"))
        self.assertEqual(manifest["database_sha256"], cli.file_hash(snapshot / "database.sql"))

    def test_restart_failure_does_not_replace_the_original_snapshot_error(self):
        _, _, action, _ = self.snapshot_context()
        action.side_effect = [None, RuntimeError("Docker startup failed")]
        with (
            patch("sys.stderr") as output,
            patch.object(cli, "copy_snapshot_file", side_effect=OSError(errno.ENOSPC, "disk capacity")),
        ):
            with self.assertRaisesRegex(shutil.Error, "disk capacity"):
                cli.snapshot("test")
        stderr = "".join(write_call.args[0] for write_call in output.write.call_args_list)
        self.assertIn("Docker startup failed", stderr)
        self.assertEqual(list((self.root / "snapshots").iterdir()), [])

    def test_start_port_conflict_keeps_standard_https_project_binding(self):
        cfg = {"browser_gate_token": "fixture", "https_port": 443, "url": "https://127.0.0.3"}
        secret = self.root / "secret"
        project = self.root / "wsc-local.json"
        secret_contents = "HTTP_PORT=8087\nHTTPS_PORT=443\nMAIL_PORT=8089\n"
        secret.write_text(secret_contents, encoding="utf-8")
        project.write_text(json.dumps(cfg), encoding="utf-8")
        startup = SimpleNamespace(returncode=1, stdout="", stderr="bind: address already in use")
        with (
            patch.object(cli, "read_project", return_value=(cfg, self.root, secret)),
            patch.object(cli, "ensure_fastcgi_request_metadata", return_value=False),
            patch.object(cli, "compose", return_value=startup) as compose,
        ):
            with self.assertRaisesRegex(RuntimeError, r"HTTPS auf Port 443 behalten ihre Portzuordnung") as error:
                cli.action("test", "start", "up", "-d")

        compose.assert_called_once_with("test", "up", "-d")
        runtime_log = self.root / "logs/runtime.log"
        self.assertIn(str(runtime_log), str(error.exception))
        self.assertEqual(runtime_log.read_text(encoding="utf-8"), startup.stderr)
        self.assertEqual(secret.read_text(encoding="utf-8"), secret_contents)
        self.assertEqual(json.loads(project.read_text(encoding="utf-8")), cfg)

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
