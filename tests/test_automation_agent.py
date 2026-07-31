import unittest

from automation_agent import NewsAutomationAgent


class FakeWordPressAPI:
    def __init__(self):
        self.created = []
        self.existing = None

    def find_post_by_slug(self, slug):
        return self.existing

    def create_post(self, **kwargs):
        self.created.append(kwargs)
        return {"id": 42, **kwargs}

    def update_post(self, post_id, **kwargs):
        return {"id": post_id, **kwargs}

    def upload_media(self, **kwargs):
        return {"id": 7, "source_url": "https://example.com/image.jpg"}

    def get_media(self, media_id):
        return {"id": media_id, "source_url": "https://example.com/image.jpg"}


class NewsAutomationAgentTests(unittest.TestCase):
    def test_deduplication_reuses_existing_post(self):
        api = FakeWordPressAPI()
        api.existing = {"id": 99, "status": "draft"}
        result = NewsAutomationAgent(wp_api=api).publish_simple_news(
            "Post", "Conteúdo", deduplication_key="source:1"
        )
        self.assertEqual(99, result["id"])
        self.assertTrue(result["_deduplicated"])
        self.assertEqual([], api.created)

    def test_simple_post_gets_deterministic_slug(self):
        api = FakeWordPressAPI()
        NewsAutomationAgent(wp_api=api).publish_simple_news(
            "Post", "<p><strong>Texto</strong></p>", deduplication_key="source:1"
        )
        created = api.created[0]
        self.assertTrue(created["slug"].startswith("automation-"))
        self.assertIn("<strong>Texto</strong>", created["content"])

    def test_existing_post_can_be_updated_explicitly(self):
        api = FakeWordPressAPI()
        api.existing = {"id": 99, "status": "draft"}
        result = NewsAutomationAgent(wp_api=api).publish_simple_news(
            "Post",
            "<h4>Título</h4>",
            deduplication_key="source:1",
            update_existing=True,
        )
        self.assertEqual(99, result["id"])
        self.assertTrue(result["_updated_existing"])
        self.assertIn('class="wp-block-heading"', result["content"])

    def test_uploaded_image_uses_wordpress_source_url(self):
        api = FakeWordPressAPI()
        NewsAutomationAgent(wp_api=api).publish_news_with_image(
            "Post", "Texto", "image.jpg", deduplication_key="image:1"
        )
        self.assertIn("https://example.com/image.jpg", api.created[0]["content"])
        self.assertEqual(7, api.created[0]["featured_image_id"])

    def test_yoast_fields_and_public_slug_are_sent(self):
        api = FakeWordPressAPI()
        NewsAutomationAgent(wp_api=api).publish_simple_news(
            "IRPF 2026",
            "Conteúdo",
            slug="irpf-2026-guia",
            seo={
                "focus_keyphrase": "IRPF 2026",
                "title": "IRPF 2026: guia",
                "meta_description": "Descrição do conteúdo.",
            },
        )
        created = api.created[0]
        self.assertEqual("irpf-2026-guia", created["slug"])
        self.assertEqual("IRPF 2026", created["meta"]["_yoast_wpseo_focuskw"])
        self.assertEqual("IRPF 2026: guia", created["meta"]["_yoast_wpseo_title"])
        self.assertEqual(
            "Descrição do conteúdo.", created["meta"]["_yoast_wpseo_metadesc"]
        )


if __name__ == "__main__":
    unittest.main()
