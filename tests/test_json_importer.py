import unittest

from json_importer import JSONPostImporter


class FakeAgent:
    def __init__(self):
        self.calls = []

    def publish_simple_news(self, **kwargs):
        self.calls.append(kwargs)
        return {"id": 123, "status": kwargs["status"]}


class JSONPostImporterTests(unittest.TestCase):
    def test_normalization_creates_stable_deduplication_key(self):
        importer = JSONPostImporter(agent=FakeAgent())
        post = {"title": "Post", "content": "<p>Conteúdo</p>"}
        first = importer.normalize_post(post)
        second = importer.normalize_post(post)
        self.assertEqual(first["deduplication_key"], second["deduplication_key"])
        self.assertTrue(first["deduplication_key"].startswith("json:"))

    def test_normalization_is_idempotent_with_optional_taxonomies(self):
        importer = JSONPostImporter(agent=FakeAgent())
        post = {
            "title": "Post",
            "content": "Conteúdo",
            "categories": [7, 1, 5],
            "tags": None,
        }
        first = importer.normalize_post(post)
        second = importer.normalize_post(first)
        self.assertEqual(first, second)
        self.assertTrue(importer.validate_post(second))

    def test_import_passes_deduplication_key(self):
        agent = FakeAgent()
        result = JSONPostImporter(agent=agent).import_single(
            {"title": "Post", "content": "Conteúdo", "status": "draft"}
        )
        self.assertEqual(123, result["id"])
        self.assertTrue(agent.calls[0]["deduplication_key"].startswith("json:"))

    def test_import_passes_update_existing_flag(self):
        agent = FakeAgent()
        JSONPostImporter(agent=agent).import_single(
            {"title": "Post", "content": "Conteúdo"},
            update_existing=True,
        )
        self.assertTrue(agent.calls[0]["update_existing"])

    def test_empty_content_is_rejected(self):
        importer = JSONPostImporter(agent=FakeAgent())
        result = importer.import_single({"title": "Post", "content": ""})
        self.assertIn("error", result)

    def test_invalid_status_is_rejected(self):
        importer = JSONPostImporter(agent=FakeAgent())
        result = importer.import_single(
            {"title": "Post", "content": "Texto", "status": "invalid"}
        )
        self.assertIn("error", result)

    def test_seo_and_slug_are_normalized(self):
        importer = JSONPostImporter(agent=FakeAgent())
        normalized = importer.normalize_post(
            {
                "title": "Post",
                "content": "Conteúdo",
                "seo": {
                    "focus_keyphrase": "  IRPF 2026  ",
                    "title": "  Título SEO  ",
                    "meta_description": "  Descrição  ",
                    "slug": "IRPF 2026: Guia Completo",
                },
            }
        )
        self.assertEqual("irpf-2026-guia-completo", normalized["slug"])
        self.assertEqual("IRPF 2026", normalized["seo"]["focus_keyphrase"])
        self.assertEqual("Título SEO", normalized["seo"]["title"])
        self.assertEqual("Descrição", normalized["seo"]["meta_description"])

    def test_invalid_seo_shape_is_rejected(self):
        importer = JSONPostImporter(agent=FakeAgent())
        with self.assertRaises(ValueError):
            importer.normalize_post(
                {"title": "Post", "content": "Conteúdo", "seo": "inválido"}
            )


if __name__ == "__main__":
    unittest.main()
