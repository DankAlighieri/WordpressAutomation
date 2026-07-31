"""Importa posts de JSON com pré-visualização e confirmação explícita."""

import argparse
import logging
from typing import List

from json_importer import JSONPostImporter
from utils import ReadabilityAnalyzer


logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Importar posts JSON no WordPress")
    parser.add_argument("file", nargs="?", default="post.json", help="Arquivo JSON")
    parser.add_argument(
        "--execute",
        action="store_true",
        help="Executa a criação. Sem esta opção, apenas mostra a prévia.",
    )
    parser.add_argument(
        "--allow-publish",
        action="store_true",
        help="Permite status publish. Sem esta opção, publicações viram rascunho.",
    )
    parser.add_argument(
        "--update-existing",
        action="store_true",
        help="Atualiza o post com a mesma chave, em vez de apenas reutilizá-lo.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    importer = JSONPostImporter()

    data = importer.load_json(args.file)
    posts: List[dict] = data if isinstance(data, list) else [data]
    normalized = [importer.normalize_post(post) for post in posts]

    print("\nPRÉVIA DA IMPORTAÇÃO")
    print("=" * 60)
    for index, post in enumerate(normalized, 1):
        print(f"{index}. {post['title']} [{post['status']}]")
        if post.get("seo"):
            print(f"   Frase-chave: {post['seo'].get('focus_keyphrase') or '-'}")
            print(f"   Título SEO: {post['seo'].get('title') or '-'}")
            print(f"   Metadescrição: {post['seo'].get('meta_description') or '-'}")
            seo_title = post["seo"].get("title", "")
            meta_description = post["seo"].get("meta_description", "")
            if seo_title and not 30 <= len(seo_title) <= 60:
                print(f"   ⚠ Título SEO com {len(seo_title)} caracteres (recomendado: 30–60)")
            if meta_description and not 120 <= len(meta_description) <= 160:
                print(
                    f"   ⚠ Metadescrição com {len(meta_description)} caracteres "
                    "(recomendado: 120–160)"
                )
        readability = ReadabilityAnalyzer.analyze(post["content"])
        print(
            "   Legibilidade aproximada: "
            f"{readability['transition_percentage']}% das frases com transição; "
            f"{readability['average_sentence_words']} palavras por frase"
        )

    if not args.execute:
        print("\nNenhuma alteração foi feita. Use --execute para criar os posts.")
        return 0

    if not args.allow_publish:
        publish_count = sum(post["status"] == "publish" for post in normalized)
        for post in normalized:
            if post["status"] == "publish":
                post["status"] = "draft"
        if publish_count:
            print(f"\n{publish_count} publicação(ões) convertida(s) para rascunho.")

    results = importer.import_batch(
        normalized, update_existing=args.update_existing
    )
    importer.print_summary(results)
    return 1 if any("error" in result for result in results) else 0


if __name__ == "__main__":
    raise SystemExit(main())
