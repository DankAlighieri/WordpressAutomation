"""
Importador de JSON para Posts WordPress
Converte JSON em posts e publica automaticamente
"""

import json
import logging
import hashlib
from typing import TYPE_CHECKING, Dict, List, Optional, Union
from pathlib import Path
from config import ALLOWED_POST_STATUSES

if TYPE_CHECKING:
    from automation_agent import NewsAutomationAgent

logger = logging.getLogger(__name__)


class JSONPostImporter:
    """Importador de posts em formato JSON."""

    def __init__(self, agent: Optional["NewsAutomationAgent"] = None):
        """Inicializa o importador."""
        self.agent = agent
        self.validated_posts = []

    def _get_agent(self) -> "NewsAutomationAgent":
        if self.agent is None:
            from automation_agent import NewsAutomationAgent

            self.agent = NewsAutomationAgent()
        return self.agent

    def load_json(self, source: Union[str, Dict]) -> Union[Dict, List[Dict]]:
        """
        Carrega JSON de arquivo ou string.

        Args:
            source: Caminho do arquivo, string JSON ou dicionário

        Returns:
            Dados do JSON parseados

        Example:
            >>> importer = JSONPostImporter()
            >>> # De arquivo
            >>> data = importer.load_json("posts.json")
            >>> # De string
            >>> data = importer.load_json('{"title": "Post"}')
            >>> # De dicionário
            >>> data = importer.load_json({"title": "Post"})
        """
        logger.info("📂 Carregando JSON...")

        # Se for dicionário, retorna direto
        if isinstance(source, dict):
            logger.info("✓ JSON carregado de dicionário")
            return source

        # Se for string JSON válida
        if isinstance(source, str):
            try:
                data = json.loads(source)
                logger.info("✓ JSON carregado de string")
                return data
            except json.JSONDecodeError:
                pass

            # Se for caminho de arquivo
            if Path(source).exists():
                with open(source, "r", encoding="utf-8") as f:
                    data = json.load(f)
                logger.info(f"✓ JSON carregado de arquivo: {source}")
                return data

            raise ValueError(f"Arquivo não encontrado: {source}")

        raise TypeError("Source deve ser dict, string JSON ou caminho de arquivo")

    def validate_post(self, post: Dict) -> bool:
        """
        Valida estrutura do post.

        Args:
            post: Dados do post

        Returns:
            True se válido
        """
        required_fields = ["title", "content"]

        for field in required_fields:
            if (
                field not in post
                or not isinstance(post[field], str)
                or not post[field].strip()
            ):
                logger.warning(f"⚠️  Campo obrigatório ausente: {field}")
                return False

        if post.get("status", "draft") not in ALLOWED_POST_STATUSES:
            logger.warning(f"⚠️  Status inválido: {post.get('status')}")
            return False

        for field in ("categories", "tags"):
            values = post.get(field)
            if values is not None and (
                not isinstance(values, list)
                or any(not isinstance(value, int) for value in values)
            ):
                logger.warning(f"⚠️  {field} deve ser uma lista de IDs inteiros")
                return False

        return True

    def normalize_post(self, post: Dict) -> Dict:
        """
        Normaliza post JSON para formato do agente.

        Aceita formatos:
        1. Minimal: {"title": "...", "content": "..."}
        2. WordPress: {"title": {"rendered": "..."}, "content": {"rendered": "..."}}
        3. Custom: Qualquer estrutura com mapeamento flexível

        Args:
            post: Dados brutos do post

        Returns:
            Post normalizado
        """
        normalized = {
            "title": "",
            "content": "",
            "excerpt": "",
            "status": "draft",
            "categories": None,
            "tags": None,
            "deduplication_key": None,
            "slug": "",
            "seo": {},
        }

        # Extrai título
        if "title" in post:
            if isinstance(post["title"], dict):
                normalized["title"] = post["title"].get("rendered", "")
            else:
                normalized["title"] = post["title"]

        # Extrai conteúdo
        if "content" in post:
            if isinstance(post["content"], dict):
                normalized["content"] = post["content"].get("rendered", "")
            else:
                normalized["content"] = post["content"]

        # Extrai resumo
        if "excerpt" in post:
            if isinstance(post["excerpt"], dict):
                normalized["excerpt"] = post["excerpt"].get("rendered", "")
            else:
                normalized["excerpt"] = post["excerpt"]

        # Extrai status
        if "status" in post:
            normalized["status"] = post["status"]

        # Extrai categorias
        if "categories" in post:
            if post["categories"] is None or post["categories"] == "":
                normalized["categories"] = None
            elif isinstance(post["categories"], list):
                normalized["categories"] = post["categories"]
            else:
                normalized["categories"] = [post["categories"]]

        # Extrai tags
        if "tags" in post:
            if post["tags"] is None or post["tags"] == "":
                normalized["tags"] = None
            elif isinstance(post["tags"], list):
                normalized["tags"] = post["tags"]
            else:
                normalized["tags"] = [post["tags"]]

        normalized["deduplication_key"] = (
            post.get("deduplication_key")
            or post.get("source_url")
            or post.get("link")
        )

        seo = post.get("seo") or {}
        if not isinstance(seo, dict):
            raise ValueError("seo deve ser um objeto JSON")
        from utils import TextFormatter

        requested_slug = str(post.get("slug") or seo.get("slug") or "").strip()
        normalized["slug"] = TextFormatter.create_slug(requested_slug)
        normalized["seo"] = {
            "focus_keyphrase": str(seo.get("focus_keyphrase") or "").strip(),
            "title": str(seo.get("title") or "").strip(),
            "meta_description": str(seo.get("meta_description") or "").strip(),
        }

        # Se não houver resumo, gera a partir do conteúdo
        if not normalized["excerpt"] and normalized["content"]:
            from utils import ContentCleaner

            normalized["excerpt"] = ContentCleaner.extract_plain_text_excerpt(
                normalized["content"], max_length=150
            )

        if not normalized["deduplication_key"]:
            fingerprint = f"{normalized['title']}\n{normalized['content']}"
            normalized["deduplication_key"] = (
                "json:" + hashlib.sha256(fingerprint.encode("utf-8")).hexdigest()
            )

        return normalized

    def import_single(
        self,
        post: Dict,
        validate: bool = True,
        update_existing: bool = False,
    ) -> Dict:
        """
        Importa um post individual.

        Args:
            post: Dados do post
            validate: Se deve validar antes

        Returns:
            Resultado da publicação

        Example:
            >>> importer = JSONPostImporter()
            >>> post_data = {"title": "Meu Post", "content": "<p>Conteúdo</p>"}
            >>> result = importer.import_single(post_data)
        """
        # Normalizar
        normalized = self.normalize_post(post)
        if validate and not self.validate_post(normalized):
            logger.error(f"❌ Post inválido: {normalized.get('title', 'Sem título')}")
            return {"error": "Post inválido", "title": normalized.get("title", "")}

        logger.info(f"📝 Importando: {normalized['title']}")

        # Publicar
        try:
            result = self._get_agent().publish_simple_news(
                title=normalized["title"],
                content=normalized["content"],
                excerpt=normalized["excerpt"],
                status=normalized["status"],
                categories=normalized["categories"],
                tags=normalized["tags"],
                deduplication_key=normalized["deduplication_key"],
                update_existing=update_existing,
                slug=normalized["slug"] or None,
                seo=normalized["seo"],
            )

            logger.info(f"✅ Post publicado (ID: {result.get('id')})")
            return result

        except Exception as e:
            logger.error(f"❌ Erro ao publicar: {str(e)}")
            return {"error": str(e), "title": normalized["title"]}

    def import_batch(
        self,
        posts: List[Dict],
        validate: bool = True,
        update_existing: bool = False,
    ) -> List[Dict]:
        """
        Importa múltiplos posts.

        Args:
            posts: Lista de posts
            validate: Se deve validar cada um

        Returns:
            Lista de resultados

        Example:
            >>> importer = JSONPostImporter()
            >>> posts = [
            ...     {"title": "Post 1", "content": "<p>Conteúdo 1</p>"},
            ...     {"title": "Post 2", "content": "<p>Conteúdo 2</p>"}
            ... ]
            >>> results = importer.import_batch(posts)
        """
        logger.info(f"📦 Importando {len(posts)} posts...")
        results = []

        for idx, post in enumerate(posts, 1):
            logger.info(f"[{idx}/{len(posts)}] Processando post...")
            result = self.import_single(post, validate, update_existing)
            results.append(result)

        success_count = len([r for r in results if "id" in r])
        logger.info(
            f"✅ Importação concluída: {success_count}/{len(posts)} posts publicados"
        )

        return results

    def import_from_file(
        self,
        file_path: str,
        validate: bool = True,
        update_existing: bool = False,
    ) -> List[Dict]:
        """
        Importa posts de arquivo JSON.

        Args:
            file_path: Caminho do arquivo JSON
            validate: Se deve validar

        Returns:
            Lista de resultados

        Example:
            >>> importer = JSONPostImporter()
            >>> results = importer.import_from_file("posts.json")
        """
        logger.info(f"📂 Importando de arquivo: {file_path}")

        try:
            data = self.load_json(file_path)

            # Se for lista, importa como batch
            if isinstance(data, list):
                return self.import_batch(data, validate, update_existing)

            # Se for dict único, importa como single
            else:
                result = self.import_single(data, validate, update_existing)
                return [result]

        except Exception as e:
            logger.error(f"❌ Erro ao importar arquivo: {str(e)}")
            return [{"error": str(e)}]

    def import_from_string(
        self,
        json_string: str,
        validate: bool = True,
        update_existing: bool = False,
    ) -> List[Dict]:
        """
        Importa posts de string JSON.

        Args:
            json_string: String em formato JSON
            validate: Se deve validar

        Returns:
            Lista de resultados

        Example:
            >>> importer = JSONPostImporter()
            >>> json_str = '[{"title": "Post 1", "content": "..."}]'
            >>> results = importer.import_from_string(json_str)
        """
        logger.info("📝 Importando de string JSON...")

        try:
            data = self.load_json(json_string)

            if isinstance(data, list):
                return self.import_batch(data, validate, update_existing)
            else:
                result = self.import_single(data, validate, update_existing)
                return [result]

        except Exception as e:
            logger.error(f"❌ Erro ao importar: {str(e)}")
            return [{"error": str(e)}]

    def import_from_dict(
        self,
        data: Dict,
        validate: bool = True,
        update_existing: bool = False,
    ) -> List[Dict]:
        """
        Importa posts de dicionário.

        Args:
            data: Dicionário com dados dos posts
            validate: Se deve validar

        Returns:
            Lista de resultados

        Example:
            >>> importer = JSONPostImporter()
            >>> data = {"title": "Post", "content": "..."}
            >>> results = importer.import_from_dict(data)
        """
        logger.info("🔄 Importando de dicionário...")

        if isinstance(data, list):
            return self.import_batch(data, validate, update_existing)
        else:
            result = self.import_single(data, validate, update_existing)
            return [result]

    def print_summary(self, results: List[Dict]):
        """Exibe resumo dos resultados."""
        success = len([r for r in results if "id" in r])
        failed = len([r for r in results if "error" in r])

        print("\n" + "=" * 76)
        print("📊 RESUMO DA IMPORTAÇÃO")
        print("=" * 76)
        print(f"✅ Publicados: {success}")
        print(f"❌ Erros: {failed}")
        print(f"📈 Total: {len(results)}")

        if failed > 0:
            print("\n⚠️  ERROS:")
            for r in results:
                if "error" in r:
                    print(f"  • {r.get('title', 'Sem título')}: {r['error']}")

        print("=" * 76 + "\n")


def demo_import():
    """Demonstração de uso."""
    print("\n" + "=" * 76)
    print("📥 DEMO: IMPORTADOR DE JSON")
    print("=" * 76)

    importer = JSONPostImporter()

    # Exemplo 1: De dicionário único
    print("\n1️⃣  Importar post único:")
    post = {
        "title": "IRPF 2026: Guia Completo",
        "content": "<p>A Receita Federal confirmou as regras...</p>",
        "excerpt": "Tudo que você precisa saber sobre IRPF 2026",
        "categories": [7, 1, 5],  # IDs das categorias
        "status": "draft",
    }

    result = importer.import_single(post)
    if "id" in result:
        print(f"  ✅ Post criado: ID {result['id']}")
    else:
        print(f"  ❌ Erro: {result.get('error')}")

    # Exemplo 2: De arquivo (se existir)
    import os

    if os.path.exists("posts.json"):
        print("\n2️⃣  Importar de arquivo JSON:")
        results = importer.import_from_file("posts.json")
        importer.print_summary(results)

    # Exemplo 3: De string JSON
    print("\n3️⃣  Importar de string JSON:")
    json_string = """[
        {
            "title": "Post 1",
            "content": "<p>Conteúdo 1</p>",
            "status": "draft"
        },
        {
            "title": "Post 2",
            "content": "<p>Conteúdo 2</p>",
            "status": "draft"
        }
    ]"""

    results = importer.import_from_string(json_string)
    importer.print_summary(results)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    demo_import()
