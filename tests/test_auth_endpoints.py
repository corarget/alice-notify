"""Regression tests for Yandex web-session endpoints."""

import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock, patch

from alice_notify.quasar.auth import YandexAuth


class YandexAuthEndpointTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.tempdir = tempfile.TemporaryDirectory()
        cache_path = Path(self.tempdir.name) / "session.json"
        self.auth = YandexAuth("test-token", str(cache_path))
        self.addAsyncCleanup(self.auth.aclose)
        self.addCleanup(self.tempdir.cleanup)

    async def test_csrf_token_is_read_from_iot_page(self):
        response = SimpleNamespace(text='{"csrfToken2":"csrf-test-value"}')
        get = AsyncMock(return_value=response)

        with patch.object(self.auth.client, "get", new=get):
            token = await self.auth.csrf_token()

        self.assertEqual(token, "csrf-test-value")
        get.assert_awaited_once_with("https://yandex.ru/iot")

    async def test_cookie_validation_uses_iot_storage_endpoint(self):
        response = Mock()
        response.json.return_value = {"storage": {"user": {"uid": "test-user"}}}
        get = AsyncMock(return_value=response)

        with patch.object(self.auth.client, "get", new=get):
            valid = await self.auth._cookies_ok()

        self.assertTrue(valid)
        get.assert_awaited_once_with("https://yandex.ru/iot?storage=1")


if __name__ == "__main__":
    unittest.main()
