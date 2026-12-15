import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "workbench"))
import cli


class DatabaseProfileTests(unittest.TestCase):
    def test_mysql84_creates_separate_project_profile(self):
        with tempfile.TemporaryDirectory() as temporary:
            data = Path(temporary)
            with (
                patch.object(cli, "DATA", data),
                patch.object(cli, "PROJECTS", data / "projects"),
                patch.object(cli, "SECRETS", data / "secrets"),
                patch.object(cli, "port_taken", return_value=False),
            ):
                args = cli.parser().parse_args(["create", "new", "--suite", "6.3", "--experimental", "--database", "mysql84"])
                self.assertIn("MySQL 8.4", cli.create_project(args))
                config, root, _ = cli.read_project("new")
                self.assertEqual(config["database"], "mysql84")
                self.assertEqual(cli._database_client(config), ("mysql", "MYSQL_ROOT_PASSWORD", "MYSQL_DATABASE"))
                compose = (root / "compose.yaml").read_text(encoding="utf-8")
                self.assertIn("image: mysql:8.4", compose)
                self.assertIn("mysqladmin ping", compose)

    def test_mysql80_rejected_at_create_without_migrating_existing_config(self):
        args = cli.parser().parse_args(["create", "existing", "--suite", "6.3", "--experimental", "--database", "mysql8"])
        with self.assertRaisesRegex(ValueError, "mysql84"):
            cli._create_project(args)
        existing = {"project": "existing", "php_version": "8.5", "database": "mysql8", "suite_version": "6.3"}
        self.assertIn("image: mysql:8.0", cli.compose_text(Path("/tmp/existing"), existing))
        self.assertEqual(cli._database_client(existing), ("mysql", "MYSQL_ROOT_PASSWORD", "MYSQL_DATABASE"))

    def test_import_detects_both_mysql_profiles_and_keeps_mariadb(self):
        for image, profile in (
            ("mysql:8.0.46", "mysql8"),
            ('"docker.io/library/mysql:8.4.4"', "mysql84"),
            ("mysql:8.4", "mysql84"),
            ("mariadb:10.11", "mariadb"),
        ):
            with self.subTest(image=image):
                self.assertEqual(cli.database_from_compose("    image: " + image), profile)
        self.assertEqual(cli._database_client({}), ("mariadb", "MARIADB_ROOT_PASSWORD", "MARIADB_DATABASE"))
