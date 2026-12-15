"""Verify that snapshot and restore keep the project's Compose network."""

import io
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import call, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workbench"))
import cli


class RestoreNetworkTests(unittest.TestCase):
    stop = call("qa", "stop", "stop", "--timeout", "60")

    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.site = self.root / "site"
        self.site.mkdir()
        (self.site / "global.php").write_bytes(b"before restore")
        self.archive = self.root / "snapshot"
        saved = self.archive / "site"
        saved.mkdir(parents=True)
        (saved / "global.php").write_bytes(b"verified site")
        self.dump = self.archive / "database.sql"
        self.dump.write_text("synthetic database contents", encoding="utf-8")
        (self.archive / "manifest.json").write_text(json.dumps({
            "files_sha256": cli.tree_hash(saved),
            "database_sha256": cli.file_hash(self.dump),
        }), encoding="utf-8")
        self.cfg = {"suite_version": "6.3", "php_version": "8.6", "database": "mariadb"}
        self.success = SimpleNamespace(returncode=0, stdout="fixture", stderr="")
        self.start_patch(patch.object(cli, "read_project", return_value=(self.cfg, self.root, self.root / "secrets")))
        self.status = self.start_patch(patch.object(cli, "project_status", return_value={"running": True, "files_available": True}))
        self.action = self.start_patch(patch.object(cli, "action"))
        self.compose = self.start_patch(patch.object(cli, "compose", return_value=self.success))
        self.start_patch(patch("sys.stdout", new_callable=io.StringIO))

    def start_patch(self, manager):
        self.addCleanup(manager.stop)
        return manager.start()

    def test_snapshot_of_stopped_project_stops_only_the_database_it_started(self):
        self.status.return_value["running"] = False
        snapshot = cli.snapshot("qa")
        self.assertTrue((snapshot / "manifest.json").is_file())
        self.assertEqual(self.action.call_args_list, [call("qa", "stop", "stop", "--timeout", "60", "database")])
        self.assertEqual(self.compose.call_args_list[0], call("qa", "up", "-d", "--wait", "database"))

    def test_partial_stack_is_left_alone(self):
        for service in ("database", "web", "mail"):
            self.status.return_value.update(running=service == "web", services=[{"name": service, "state": "running"}])
            with self.subTest(service=service):
                with self.assertRaisesRegex(ValueError, "teilweise"):
                    cli.snapshot("qa")
                with self.assertRaisesRegex(ValueError, "teilweise"):
                    cli.restore("qa", self.archive, yes=True)
        self.action.assert_not_called()
        self.compose.assert_not_called()

    def test_directory_restore_rejects_mismatched_profiles_before_using_services(self):
        path = self.archive / "manifest.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        for key, value in (("suite_version", "6.2"), ("database", "mysql84"), ("database", None)):
            with self.subTest(key=key, value=value):
                path.write_text(json.dumps({**data, key: value}), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "Zielprojekt"):
                    cli.restore("qa", self.archive, yes=True)
        self.status.assert_not_called()
        self.action.assert_not_called()
        self.compose.assert_not_called()

    def test_mysql84_snapshot_and_restore_use_mysql_clients(self):
        self.cfg["database"] = "mysql84"
        snapshot = cli.snapshot("qa")
        self.assertEqual(json.loads((snapshot / "manifest.json").read_text())["database"], "mysql84")
        with patch.object(cli, "snapshot", return_value=snapshot):
            cli.restore("qa", snapshot, yes=True)

        self.assertTrue((snapshot / "manifest.json").is_file())
        commands = [entry.args[-1] for entry in self.compose.call_args_list if entry.args[1] == "exec"]
        self.assertEqual(len(commands), 3)
        self.assertTrue(all(command.startswith("mysqldump ") for command in commands[:1]))
        self.assertTrue(all(command.startswith("mysql ") for command in commands[1:]))
        self.assertTrue(all('"$MYSQL_ROOT_PASSWORD"' in command for command in commands))
        self.assertEqual(self.action.call_args_list, [
            self.stop, call("qa", "start", "up", "-d"),
            self.stop, call("qa", "start", "up", "-d"),
        ])

    def test_incomplete_core_import_rejects_restore_before_using_services(self):
        (self.root / cli.CORE_ZIP_IMPORT_PENDING).touch()

        with self.assertRaisesRegex(ValueError, "Core-ZIP-Import ist unterbrochen"):
            cli.restore("qa", self.archive, yes=True)

        self.action.assert_not_called()
        self.compose.assert_not_called()

    def test_invalid_dump_is_detected_before_using_services(self):
        self.dump.write_bytes(bytes([255]))
        manifest = self.archive / "manifest.json"
        data = json.loads(manifest.read_text(encoding="utf-8"))
        data["database_sha256"] = cli.file_hash(self.dump)
        manifest.write_text(json.dumps(data), encoding="utf-8")

        with self.assertRaises(UnicodeDecodeError):
            cli.restore("qa", self.archive, yes=True)

        self.action.assert_not_called()
        self.compose.assert_not_called()
        self.assertEqual((self.site / "global.php").read_bytes(), b"before restore")

    def test_restore_keeps_network_and_restarts_previously_running_services(self):
        with patch.object(cli, "snapshot", return_value=self.root / "safety"):
            cli.restore("qa", self.archive, yes=True)

        self.assertEqual(self.action.call_args_list, [self.stop, call("qa", "start", "up", "-d")])
        self.assertEqual(self.compose.call_args_list[0], call("qa", "up", "-d", "--wait", "database"))
        self.assertEqual(self.compose.call_args_list[-1].kwargs["input_text"], self.dump.read_text(encoding="utf-8"))
        self.assertEqual((self.site / "global.php").read_bytes(), b"verified site")
        self.assertEqual(list(self.root.glob(".wsc-restore-*")), [])

    def test_restore_preserves_stopped_state_without_removing_network(self):
        self.status.return_value["running"] = False
        with patch.object(cli, "snapshot", return_value=self.root / "safety"):
            cli.restore("qa", self.archive, yes=True)

        self.assertEqual(self.action.call_args_list, [self.stop, self.stop])
        self.assertEqual((self.site / "global.php").read_bytes(), b"verified site")

    def test_failed_import_stops_services_and_preserves_original_site(self):
        self.compose.side_effect = [self.success, self.success, SimpleNamespace(
            returncode=1, stdout="", stderr="fixture import failure",
        )]
        self.action.side_effect = [None, RuntimeError("fixture cleanup failure")]
        with (
            patch.object(cli, "snapshot", return_value=self.root / "safety"),
            patch("sys.stderr", new_callable=io.StringIO) as stderr,
        ):
            with self.assertRaisesRegex(RuntimeError, "fixture import failure") as error:
                cli.restore("qa", self.archive, yes=True)

        self.assertIn(str(self.root / "safety"), str(error.exception))
        self.assertIn("fixture cleanup failure", stderr.getvalue())
        self.assertEqual(self.action.call_args_list, [self.stop, self.stop])
        self.assertEqual((self.site / "global.php").read_bytes(), b"before restore")
        self.assertEqual(list(self.root.glob(".wsc-restore-*")), [])

    def test_failed_safety_snapshot_does_not_stop_existing_services(self):
        with patch.object(cli, "snapshot", side_effect=RuntimeError("fixture snapshot failure")):
            with self.assertRaisesRegex(RuntimeError, "fixture snapshot failure"):
                cli.restore("qa", self.archive, yes=True)

        self.action.assert_not_called()
        self.compose.assert_not_called()
        self.assertEqual((self.site / "global.php").read_bytes(), b"before restore")
