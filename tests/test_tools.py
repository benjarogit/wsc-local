"""WoltLab tool preconditions and recovery lifecycle, without external downloads."""
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import call, patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'workbench'))
import cli


class DockerSetupFailureTests(unittest.TestCase):
    def test_setup_reports_network_errors_and_keeps_project_retryable(self):
        cases = {
            "all predefined address pools have been fully subnetted": "keine freien Subnetze",
            "Pool overlaps with other one on this address space": "überschneidet sich",
            "bind: address already in use\nall predefined address pools have been fully subnetted": "keine freien Subnetze",
            "failed to resolve image tag": "Docker konnte den Vorgang",
        }
        for error, expected in cases.items():
            with self.subTest(error=error), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                site = root / "site"
                site.mkdir()
                installer = site / "install.php"
                installer.write_text("<?php /* local setup fixture */", encoding="utf-8")
                output = f"\x1b[31mError response from daemon: {error}\x1b[0m\n"
                failure = subprocess.CompletedProcess([], 1, "", output)
                success = subprocess.CompletedProcess([], 0, "started", "")
                project = ({"name": "example", "browser_gate_token": "fixture"}, root, root / "secret")
                def setup(name):
                    return cli._project_action(name, "start", "up", "-d", "--wait")

                with patch.object(cli, "read_project", return_value=project), \
                        patch.object(cli, "ensure_fastcgi_request_metadata", return_value=False), \
                        patch.object(cli, "write_browser_preflight"), \
                        patch.object(cli, "compose", side_effect=[failure, success]) as compose, \
                        patch.object(cli, "_install_woltlab", side_effect=setup):
                    with self.assertRaises(RuntimeError) as caught:
                        cli.install_woltlab("example", "de")
                    message = str(caught.exception)
                    self.assertIn(expected, message.splitlines()[0])
                    self.assertIn(error, message)
                    self.assertIn(str(root / "logs/runtime.log"), message)
                    self.assertNotIn("\x1b", message)
                    self.assertEqual((root / "logs/runtime.log").read_text(encoding="utf-8"), output.strip())
                    self.assertEqual(json.loads((root / "installation-state.json").read_text())["state"], "failed")
                    self.assertTrue(installer.is_file())
                    if error.startswith("failed to resolve"):
                        self.assertNotIn("Subnetz", message)
                    compose.assert_called_once_with("example", "up", "-d", "--wait")
                    self.assertEqual(cli.install_woltlab("example", "de"), "started")
                    self.assertEqual(compose.call_count, 2)
                    self.assertFalse((root / "logs/runtime.log").exists())

    def test_network_failure_during_port_retry_restores_original_binding(self):
        cases = {
            "all predefined address pools have been fully subnetted": "keine freien Subnetze",
            "bind: address already in use\nPool overlaps with other one on this address space": "überschneidet sich",
        }
        first_error = "bind: address already in use"
        for retry_error, expected in cases.items():
            with self.subTest(retry_error=retry_error), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                config = root / "wsc-local.json"
                secret = root / "secret"
                original = {"browser_gate_token": "fixture", "http_port": 8090, "https_port": 8091,
                            "mail_port": 8092, "url": "http://127.0.0.1:8090"}
                original_config = json.dumps(original)
                original_environment = "HTTP_PORT=8090\nHTTPS_PORT=8091\nMAIL_PORT=8092\n"
                config.write_text(original_config, encoding="utf-8")
                secret.write_text(original_environment, encoding="utf-8")
                first = subprocess.CompletedProcess([], 1, "", first_error)
                success = subprocess.CompletedProcess([], 0, "", "")
                retry = subprocess.CompletedProcess([], 1, "", retry_error)

                with (
                    patch.object(cli, "read_project", return_value=(dict(original), root, secret)),
                    patch.object(cli, "ensure_fastcgi_request_metadata", return_value=False),
                    patch.object(cli, "reserved_ports", return_value=set()),
                    patch.object(cli, "port_taken", return_value=False),
                    patch.object(cli, "compose", side_effect=[first, success, success, retry]) as compose,
                ):
                    with self.assertRaises(RuntimeError) as caught:
                        cli.action("example", "start", "up", "-d")

                self.assertIn(expected, str(caught.exception).splitlines()[0])
                self.assertEqual((root / "logs/runtime.log").read_text(encoding="utf-8"), f"{first_error}\n{retry_error}")
                self.assertEqual(config.read_text(encoding="utf-8"), original_config)
                self.assertEqual(secret.read_text(encoding="utf-8"), original_environment)
                self.assertEqual(compose.call_args_list, [
                    call("example", "up", "-d"), call("example", "down", "--remove-orphans"),
                    call("example", "rm", "--force", "--stop", "web"), call("example", "up", "-d", "--force-recreate"),
                ])


class WoltLabToolTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
        (self.root/'site').mkdir();(self.root/'site/global.php').write_text('<?php')
        self.reader=patch.object(cli,'read_project',return_value=({'url':'https://test.localhost:8081'},self.root,self.root/'secret'))
        self.reader.start()
    def tearDown(self):
        self.reader.stop();self.temp.cleanup()

    def test_recovery_rejects_html_before_backup_and_file_creation(self):
        with patch.object(cli.urllib.request,'urlopen',return_value=io.BytesIO(b'<html>not a script</html>')),patch.object(cli,'snapshot') as snapshot:
            with self.assertRaises(ValueError):cli.recovery_install('test',True)
            snapshot.assert_not_called()
        self.assertFalse((self.root/'site/wsc-recovery.php').exists())

    def test_recovery_can_be_installed_and_removed_with_integrity_check(self):
        content=b'<?php /* official tool fixture */'
        with patch.object(cli.urllib.request,'urlopen',return_value=io.BytesIO(content)),patch.object(cli,'snapshot',return_value=self.root/'snapshots/one') as snapshot:
            result=cli.recovery_install('test',True)
            snapshot.assert_called_once_with('test')
        self.assertIn('https://test.localhost:8081/wsc-recovery.php',result)
        self.assertEqual(content,(self.root/'site/wsc-recovery.php').read_bytes())
        manifest=json.loads((self.root/'recovery-tool.json').read_text())
        self.assertEqual(cli.RECOVERY_URL,manifest['source'])
        cli.recovery_remove('test',True)
        self.assertFalse((self.root/'site/wsc-recovery.php').exists())
        self.assertFalse((self.root/'recovery-tool.json').exists())

    def test_recovery_also_removes_only_recognized_authentication_files(self):
        with patch.object(cli.urllib.request,'urlopen',return_value=io.BytesIO(b'<?php')),patch.object(cli,'snapshot',return_value=self.root/'snapshot'):
            cli.recovery_install('test',True)
        auth=self.root/'site/wsc-recovery-auth.php';auth.write_text('<?php changed')
        with self.assertRaises(ValueError):cli.recovery_remove('test',True)
        self.assertTrue((self.root/'site/wsc-recovery.php').exists())
        auth.write_text('<?php exit; /* --- DO NOT EDIT THIS FILE --- */ ?>\n1793200000\n'+'a'*40)
        cli.recovery_remove('test',True)
        self.assertFalse(auth.exists())
        self.assertFalse((self.root/'site/wsc-recovery.php').exists())

    def test_changed_recovery_file_is_preserved(self):
        with patch.object(cli.urllib.request,'urlopen',return_value=io.BytesIO(b'<?php')),patch.object(cli,'snapshot',return_value=self.root/'snapshot'):
            cli.recovery_install('test',True)
        target=self.root/'site/wsc-recovery.php';target.write_text('<?php changed')
        with self.assertRaises(ValueError):cli.recovery_remove('test',True)
        self.assertTrue(target.exists())

    def test_tool_preparation_requires_an_installed_suite(self):
        (self.root/'site/global.php').unlink()
        with patch.object(cli,'snapshot') as snapshot:
            for topic in ('domain','directory','migration'):
                with self.subTest(topic=topic),self.assertRaises(ValueError):cli.guide('test',topic)
            with self.assertRaises(ValueError):cli.recovery_install('test',True)
            snapshot.assert_not_called()

    def test_guides_create_the_right_backup_and_explain_scope(self):
        for topic in ('domain','directory','migration'):
            with self.subTest(topic=topic),patch.object(cli,'snapshot',return_value=self.root/'backup') as snapshot:
                text=cli.guide('test',topic)
                snapshot.assert_called_once_with('test',export=topic=='migration')
                self.assertIn('https://manual.woltlab.com/',text)
                self.assertIn('backup',text)
