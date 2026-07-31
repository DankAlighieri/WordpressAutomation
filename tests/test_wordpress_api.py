import unittest
from unittest.mock import Mock, patch

import requests

from wordpress_api import WordPressAPI


class FakeResponse:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code
        self.content = b"{}" if payload is not None else b""
        self.text = ""

    def raise_for_status(self):
        if self.status_code >= 400:
            error = requests.exceptions.HTTPError()
            error.response = self
            raise error

    def json(self):
        return self._payload


class WordPressAPITests(unittest.TestCase):
    def setUp(self):
        self.api = WordPressAPI()
        self.api.session = Mock()

    def test_post_is_not_retried_after_timeout(self):
        self.api.session.request.side_effect = requests.exceptions.Timeout()
        with self.assertRaises(requests.exceptions.Timeout):
            self.api._make_request("POST", "https://example.com/posts", data={})
        self.assertEqual(1, self.api.session.request.call_count)

    @patch("wordpress_api.time.sleep", return_value=None)
    def test_get_is_retried_after_timeout(self, _sleep):
        self.api.session.request.side_effect = [
            requests.exceptions.Timeout(),
            FakeResponse({"ok": True}),
        ]
        result = self.api._make_request("GET", "https://example.com/posts")
        self.assertEqual({"ok": True}, result)
        self.assertEqual(2, self.api.session.request.call_count)

    def test_invalid_status_is_rejected_before_request(self):
        with self.assertRaises(ValueError):
            self.api.create_post("Post", "Conteúdo", status="invalid")
        self.api.session.request.assert_not_called()

    def test_find_post_by_slug(self):
        self.api.session.request.return_value = FakeResponse([{"id": 10}])
        self.assertEqual(10, self.api.find_post_by_slug("automation-test")["id"])
        params = self.api.session.request.call_args.kwargs["params"]
        self.assertEqual(
            "publish,future,draft,pending,private", params["status"]
        )


if __name__ == "__main__":
    unittest.main()
