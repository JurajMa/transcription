"""Credential tests use synthetic data only, never the user's real entry."""
import ctypes
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

import windows_credentials as credentials


class CredentialTests(unittest.TestCase):
    def read_blob(self, blob):
        buffer = (ctypes.c_ubyte * len(blob)).from_buffer_copy(blob)
        record = credentials._Credential()
        record.CredentialBlobSize = len(blob)
        record.CredentialBlob = buffer

        def read(target, kind, flags, output):
            self.assertEqual((target, kind, flags), (credentials.TARGET, 1, 0))
            ctypes.cast(output, ctypes.POINTER(ctypes.POINTER(credentials._Credential)))[0] = ctypes.pointer(record)
            return True

        api = SimpleNamespace(CredReadW=Mock(side_effect=read), CredFree=Mock())
        with patch.object(credentials.sys, "platform", "win32"), patch.object(ctypes, "WinDLL", return_value=api):
            result = credentials.read_openai_key()
        api.CredFree.assert_called_once()
        return result

    def test_unicode_credential(self):
        self.assertEqual(self.read_blob("synthetic-test-value".encode("utf-16-le")), "synthetic-test-value")

    def test_malformed_and_empty(self):
        for blob in [b"", b"x", b"\x00\xd8", "a\x00b".encode("utf-16-le"), b"x" * 2562]:
            with self.subTest(size=len(blob)):
                self.assertIsNone(self.read_blob(blob))

    def test_missing_or_denied(self):
        api = SimpleNamespace(CredReadW=Mock(return_value=False), CredFree=Mock())
        with patch.object(credentials.sys, "platform", "win32"), patch.object(ctypes, "WinDLL", return_value=api):
            self.assertIsNone(credentials.read_openai_key())
        api.CredFree.assert_not_called()

    def test_library_error(self):
        with patch.object(credentials.sys, "platform", "win32"), patch.object(ctypes, "WinDLL", side_effect=OSError("synthetic")):
            self.assertIsNone(credentials.read_openai_key())

    def test_non_windows(self):
        with patch.object(credentials.sys, "platform", "darwin"), patch.object(ctypes, "WinDLL") as dll:
            self.assertIsNone(credentials.read_openai_key())
            dll.assert_not_called()

    def test_bridge_origin_and_once(self):
        from desktop import JsApi
        window = Mock()
        api = JsApi(SimpleNamespace(_window=window), "http://127.0.0.1:1234/")
        with patch.object(credentials, "read_openai_key", return_value="synthetic") as read:
            for url in ["https://example.invalid/", "http://127.0.0.1:1234/other", "http://127.0.0.1:4321/"]:
                window.get_current_url.return_value = url
                self.assertIsNone(api.get_saved_openai_key())
            read.assert_not_called()
            window.get_current_url.return_value = "http://127.0.0.1:1234/"
            self.assertEqual(api.get_saved_openai_key(), "synthetic")
            self.assertIsNone(api.get_saved_openai_key())
            read.assert_called_once()


if __name__ == "__main__":
    unittest.main()
