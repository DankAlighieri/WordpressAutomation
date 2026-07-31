import json
import re
import unittest

from news_processor import GutenbergFormatter, NewsProcessor
from utils import ReadabilityAnalyzer


class GutenbergFormatterTests(unittest.TestCase):
    def test_plain_text_becomes_paragraph(self):
        result = GutenbergFormatter.convert_html_to_gutenberg("Texto simples")
        self.assertIn("<!-- wp:paragraph -->", result)
        self.assertIn("<p>Texto simples</p>", result)

    def test_inline_html_is_preserved(self):
        result = GutenbergFormatter.convert_html_to_gutenberg(
            "<p>Olá <strong>mundo</strong></p>"
        )
        self.assertIn("<strong>mundo</strong>", result)
        self.assertNotIn("&lt;strong&gt;", result)

    def test_tags_with_attributes_are_converted(self):
        result = GutenbergFormatter.convert_html_to_gutenberg(
            '<h4 class="wp-block-heading"><strong>Título</strong></h4>'
        )
        self.assertIn('<!-- wp:heading {"level":4} -->', result)
        self.assertIn(
            '<h4 class="wp-block-heading"><strong>Título</strong></h4>', result
        )

    def test_list_uses_current_gutenberg_markup(self):
        result = GutenbergFormatter.convert_html_to_gutenberg(
            "<ul><li>Primeiro</li><li>Segundo</li></ul>"
        )
        self.assertIn('<ul class="wp-block-list">', result)

    def test_legacy_uagb_button_becomes_one_native_button(self):
        legacy = """
        <div class="wp-block-uagb-buttons uagb-buttons__outer-wrap">
          <div class="uagb-buttons__wrap">
            <div class="wp-block-uagb-buttons-child wp-block-button">
              <div class="uagb-button__wrapper">
                <a href="https://example.com/contact">
                  <div class="uagb-button__link"><strong>Fale conosco</strong></div>
                </a>
              </div>
            </div>
          </div>
        </div>
        """
        result = GutenbergFormatter.convert_html_to_gutenberg(legacy)
        self.assertNotIn("wp-block-uagb-buttons", result)
        self.assertNotIn("uagb-button__wrapper", result)
        self.assertEqual(1, result.count("<!-- wp:buttons -->"))
        self.assertEqual(1, result.count("<!-- wp:button "))
        self.assertIn('href="https://example.com/contact"', result)
        self.assertIn(">Fale conosco</a>", result)
        attributes = re.search(r"<!-- wp:button (\{.*?\}) -->", result)
        self.assertIsNotNone(attributes)
        json.loads(attributes.group(1))

    def test_existing_gutenberg_is_idempotent(self):
        content = "<!-- wp:paragraph --><p>Olá</p><!-- /wp:paragraph -->"
        self.assertEqual(content, GutenbergFormatter.convert_html_to_gutenberg(content))

    def test_image_requires_and_uses_source_url(self):
        with self.assertRaises(ValueError):
            GutenbergFormatter.create_image(10)
        result = GutenbergFormatter.create_image(
            10, "Descrição", image_url="https://example.com/image.jpg"
        )
        self.assertIn('src="https://example.com/image.jpg"', result)
        self.assertIn('class="wp-image-10"', result)

    def test_structured_image_uses_url(self):
        result = NewsProcessor().process_news_with_multiple_images(
            "Post",
            [
                {
                    "type": "image",
                    "image_id": 10,
                    "image_url": "https://example.com/image.jpg",
                }
            ],
        )
        self.assertIn("https://example.com/image.jpg", result["content"])

    def test_readability_analyzer_counts_transition_phrases(self):
        result = ReadabilityAnalyzer.analyze(
            "<p>Em primeiro lugar, revise os dados. Depois, envie o arquivo. "
            "O sistema confirma o resultado.</p>"
        )
        self.assertEqual(3, result["sentences"])
        self.assertEqual(2, result["transition_sentences"])
        self.assertEqual(66.7, result["transition_percentage"])


if __name__ == "__main__":
    unittest.main()
