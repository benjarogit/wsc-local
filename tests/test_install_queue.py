"""The setup client follows the queue contract rendered by WoltLab."""

import http.client
import io
import ssl
import sys
import unittest
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from urllib.error import HTTPError, URLError
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "workbench"))
import cli


class InstallQueueTests(unittest.TestCase):
    MODERN = """require(['WoltLabSuite/Core/Acp/Component/Package/Installation'], ({ startInstallation }) => {
        void startInstallation(7);
    });"""
    LEGACY = "var installation = new WCF.ACP.Package.Installation(3);"

    def test_identifies_queue_and_protocol_from_native_setup(self):
        self.assertEqual(cli.core_installation_queue(self.MODERN), ("7", True))
        self.assertEqual(cli.core_installation_queue(self.LEGACY), ("3", False))
        for page in ("", self.MODERN + self.LEGACY, self.LEGACY * 2, self.MODERN.replace("(7)", "(0)")):
            with self.subTest(page=page), self.assertRaises(RuntimeError):
                cli.core_installation_queue(page)

    def test_modern_post_uses_query_parameters_and_token_header(self):
        fields = {"queueID": "7", "step": "install", "node": "step/2"}
        origin = "https://qa63.localhost/"
        token = "dummy/+token"
        request = cli.core_installation_request(origin, "qa63.localhost", fields, token, modern=True)
        query = urlsplit(request.full_url).query
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(parse_qs(query), {key: [value] for key, value in fields.items()})
        self.assertTrue(query.startswith("install-package/&"))
        self.assertIsNone(request.data)
        headers = {key.lower(): value for key, value in request.header_items()}
        self.assertEqual(headers["x-xsrf-token"], token)
        self.assertNotIn(token, request.full_url)

    def test_legacy_post_preserves_native_form_protocol(self):
        request = cli.core_installation_request(
            "https://qa62.localhost:8443/", "qa62.localhost:8443",
            {"queueID": "3", "step": "prepare"}, "dummy/+token", modern=False,
        )
        url = urlsplit(request.full_url)
        self.assertEqual(request.get_method(), "POST")
        self.assertEqual(url.netloc, "qa62.localhost:8443")
        self.assertEqual(url.path, "/acp/index.php")
        self.assertEqual(parse_qs(url.query), {"t": ["dummy/+token"]})
        self.assertEqual(parse_qs(request.data.decode()), {"queueID": ["3"], "step": ["prepare"]})

    def test_follows_both_response_envelopes_and_updated_queue(self):
        native = {"step": "install", "queueID": 7, "node": "abcd1234"}
        self.assertEqual(cli.core_installation_result(native, "3"), ("7", "abcd1234"))
        self.assertEqual(cli.core_installation_result({"returnValues": native}, "3"), ("7", "abcd1234"))
        native["queueID"] = None
        self.assertEqual(cli.core_installation_result(native, "3"), ("3", "abcd1234"))
        self.assertEqual(cli.core_installation_result({"step": "success"}, "7"), ("7", None))

    def test_invalid_response_content_is_omitted_from_errors(self):
        marker = "private-format-marker"
        cases = (
            [marker],
            {"step": marker, "route": marker},
            {"returnValues": marker},
            {"step": "install", "node": None, "route": marker},
            {"step": "install", "node": "1", "queueID": marker},
            {"step": "install", "node": "1", "queueID": True},
            {"step": "install", "node": "1", "innerTemplate": marker},
        )
        for payload in cases:
            with self.subTest(payload=payload), self.assertRaises(RuntimeError) as error:
                cli.core_installation_result(payload, "7")
            self.assertNotIn(marker, str(error.exception))

    def test_transport_errors_omit_url_and_server_content(self):
        marker = "private-format-marker"
        request = cli.core_installation_request("https://qa63.localhost/", "qa63.localhost",
                                                {"queueID": "1", "step": "prepare"}, marker, modern=False)
        failures = (HTTPError(request.full_url, 400, marker, {}, None), URLError(marker),
                    http.client.BadStatusLine(marker), TimeoutError(marker), ssl.SSLError(marker))
        for failure in failures:
            with self.subTest(failure=type(failure)), self.assertRaises(RuntimeError) as error:
                cli.read_core_installation_response(Mock(open=Mock(side_effect=failure)), request)
            self.assertNotIn(marker, str(error.exception))
            self.assertNotIn(request.full_url, str(error.exception))
        with self.assertRaises(RuntimeError) as error:
            cli.read_core_installation_response(Mock(open=Mock(return_value=io.BytesIO(marker.encode()))), request)
        self.assertNotIn(marker, str(error.exception))

    def test_valid_native_reply_is_decoded_without_mutation(self):
        request = cli.core_installation_request("https://qa63.localhost/", "qa63.localhost",
                                                {"queueID": "1", "step": "prepare"}, "dummy-token", modern=True)
        opener = Mock(open=Mock(return_value=io.BytesIO(b'{"step":"success"}')))
        self.assertEqual(cli.read_core_installation_response(opener, request), {"step": "success"})
        opener.open.assert_called_once_with(request, timeout=300)


if __name__ == "__main__":
    unittest.main()
