import unittest
from unittest.mock import MagicMock, patch

from justpython.tls_header_auditor import check_certificate_expiration


class TlsHeaderAuditorTests(unittest.TestCase):
    @patch("justpython.tls_header_auditor.requests.get")
    def test_reads_expiration_before_streamed_response_closes(self, get):
        expiration_date = "Dec 31 23:59:59 2027 GMT"
        response = MagicMock()
        response.raw.connection.sock.getpeercert.return_value = {
            "notAfter": expiration_date
        }
        get.return_value.__enter__.return_value = response

        self.assertEqual(
            check_certificate_expiration("https://google.com"), expiration_date
        )
        get.assert_called_once_with(
            "https://google.com", timeout=5, stream=True
        )

    @patch("justpython.tls_header_auditor.requests.get")
    def test_rejects_non_https_urls(self, get):
        with self.assertLogs(
            "justpython.tls_header_auditor", level="ERROR"
        ) as logs:
            self.assertIsNone(check_certificate_expiration("http://google.com"))

        get.assert_not_called()
        self.assertIn("URL must be an HTTPS URL", logs.output[0])


if __name__ == "__main__":
    unittest.main()
