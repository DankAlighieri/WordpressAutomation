import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from rss_integration import RSSIntegration


class FakeAgent:
    def __init__(self):
        self.calls = []

    def publish_simple_news(self, **kwargs):
        self.calls.append(kwargs)
        return {"id": len(self.calls)}


def fake_parser(_url):
    entry = {
        "id": "entry-1",
        "title": "Notícia",
        "summary": '<script>alert(1)</script><p onclick="bad()">Conteúdo</p>',
        "link": "https://example.com/1",
    }
    return SimpleNamespace(bozo=False, entries=[entry])


class RSSIntegrationTests(unittest.TestCase):
    def test_state_survives_restart_and_content_is_sanitized(self):
        with tempfile.TemporaryDirectory() as temporary_dir:
            state_file = str(Path(temporary_dir) / "rss.json")
            first_agent = FakeAgent()
            first = RSSIntegration(first_agent, state_file, fake_parser)
            first.publish_from_feed("https://example.com/feed")

            self.assertNotIn("<script", first_agent.calls[0]["content"])
            self.assertNotIn("onclick", first_agent.calls[0]["content"])
            self.assertTrue(Path(state_file).exists())

            second_agent = FakeAgent()
            second = RSSIntegration(second_agent, state_file, fake_parser)
            results = second.publish_from_feed("https://example.com/feed")
            self.assertEqual([], results)
            self.assertEqual([], second_agent.calls)


if __name__ == "__main__":
    unittest.main()
