"""
Agente de Automação de Notícias.
Orquestra a coleta, processamento e publicação de notícias no WordPress.
"""

import logging
import os
import hashlib
from typing import Dict, List, Optional

from wordpress_api import WordPressAPI
from news_processor import NewsProcessor, GutenbergFormatter
from config import DEFAULT_POST_STATUS, LOG_LEVEL, LOG_FILE

# Configurar logging
os.makedirs(os.path.dirname(LOG_FILE) if os.path.dirname(LOG_FILE) else ".", exist_ok=True)
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


class NewsAutomationAgent:
    """Agente para automatizar publicação de notícias no WordPress."""

    def __init__(self, wp_api: Optional[WordPressAPI] = None):
        """Inicializa o agente com as dependências necessárias."""
        logger.info("🚀 Iniciando Agente de Automação de Notícias")
        self.wp_api = wp_api or WordPressAPI()
        self.news_processor = NewsProcessor()
        self.formatter = GutenbergFormatter()

    @staticmethod
    def _slug_for_key(deduplication_key: Optional[str]) -> Optional[str]:
        if not deduplication_key:
            return None
        digest = hashlib.sha256(deduplication_key.encode("utf-8")).hexdigest()[:24]
        return f"automation-{digest}"

    @staticmethod
    def _yoast_meta(seo: Optional[Dict]) -> Dict[str, str]:
        if not seo:
            return {}
        mapping = {
            "focus_keyphrase": "_yoast_wpseo_focuskw",
            "title": "_yoast_wpseo_title",
            "meta_description": "_yoast_wpseo_metadesc",
        }
        return {
            meta_key: str(seo[field]).strip()
            for field, meta_key in mapping.items()
            if seo.get(field)
        }

    def publish_simple_news(
        self,
        title: str,
        content: str,
        excerpt: str = "",
        status: str = DEFAULT_POST_STATUS,
        categories: Optional[List[int]] = None,
        tags: Optional[List[int]] = None,
        deduplication_key: Optional[str] = None,
        update_existing: bool = False,
        slug: Optional[str] = None,
        seo: Optional[Dict] = None,
    ) -> Dict:
        """
        Publica uma notícia simples no WordPress.

        Args:
            title: Título da notícia
            content: Conteúdo (HTML ou texto plano)
            excerpt: Resumo
            status: Status (draft, publish, pending, private)
            categories: IDs de categorias
            tags: IDs de tags

        Returns:
            Dados do post criado

        Example:
            >>> agent = NewsAutomationAgent()
            >>> post = agent.publish_simple_news(
            ...     title="Minha Notícia",
            ...     content="<p>Conteúdo aqui</p>",
            ...     status="publish"
            ... )
            >>> print(f"Post publicado: {post['id']}")
        """
        if not title or not title.strip():
            raise ValueError("O título da notícia é obrigatório")

        logger.info(f"📰 Publicando notícia: {title}")

        gutenberg_content = self.formatter.convert_html_to_gutenberg(content)

        deduplication_slug = self._slug_for_key(deduplication_key)
        post_slug = slug or deduplication_slug
        yoast_meta = self._yoast_meta(seo)
        existing = None
        if deduplication_slug:
            existing = self.wp_api.find_post_by_slug(deduplication_slug)
        if not existing and post_slug and post_slug != deduplication_slug:
            existing = self.wp_api.find_post_by_slug(post_slug)
        if existing:
            if update_existing:
                updated = self.wp_api.update_post(
                    post_id=existing["id"],
                    title=title,
                    content=gutenberg_content,
                    status=status,
                    excerpt=excerpt or title,
                    categories=categories,
                    tags=tags,
                    slug=post_slug,
                    meta=yoast_meta,
                )
                updated["_updated_existing"] = True
                logger.info(f"✅ Notícia existente atualizada (ID: {existing['id']})")
                return updated
            logger.info("⏭️ Notícia já publicada; reutilizando o post existente")
            existing["_deduplicated"] = True
            return existing

        # Cria o post
        post = self.wp_api.create_post(
            title=title,
            content=gutenberg_content,
            excerpt=excerpt or title,
            status=status,
            categories=categories,
            tags=tags,
            slug=post_slug,
            meta=yoast_meta,
        )

        logger.info(f"✅ Notícia publicada com sucesso (ID: {post.get('id')})")
        return post

    def publish_news_with_image(
        self,
        title: str,
        content: str,
        image_path: str,
        image_alt: str = "",
        excerpt: str = "",
        status: str = DEFAULT_POST_STATUS,
        categories: Optional[List[int]] = None,
        tags: Optional[List[int]] = None,
        deduplication_key: Optional[str] = None,
    ) -> Dict:
        """
        Publica notícia com imagem em destaque.

        Args:
            title: Título da notícia
            content: Conteúdo (HTML ou texto plano)
            image_path: Caminho local da imagem
            image_alt: Texto alternativo da imagem
            excerpt: Resumo
            status: Status do post
            categories: IDs de categorias

        Returns:
            Dados do post criado

        Example:
            >>> agent = NewsAutomationAgent()
            >>> post = agent.publish_news_with_image(
            ...     title="Notícia com Foto",
            ...     content="<p>Texto</p>",
            ...     image_path="imagem.jpg",
            ...     image_alt="Descrição da foto"
            ... )
        """
        logger.info(f"📰 Publicando notícia com imagem: {title}")

        try:
            slug = self._slug_for_key(deduplication_key)
            if slug:
                existing = self.wp_api.find_post_by_slug(slug)
                if existing:
                    existing["_deduplicated"] = True
                    return existing

            # Upload da imagem
            logger.info(f"📸 Enviando imagem: {image_path}")
            media = self.wp_api.upload_media(
                file_path=image_path,
                title=title,
                description=image_alt,
            )
            image_id = media.get("id")
            image_url = media.get("source_url", "")
            if not image_id or not image_url:
                raise ValueError("A API de mídia não retornou id e source_url")
            logger.info(f"✓ Imagem enviada (ID: {image_id})")

            # Processa conteúdo com imagem
            processed = self.news_processor.process_news_article(
                title=title,
                content=content,
                excerpt=excerpt,
                image_id=image_id,
                image_alt=image_alt,
                image_url=image_url,
            )

            # Cria o post
            post = self.wp_api.create_post(
                title=title,
                content=processed["content"],
                excerpt=processed["excerpt"],
                status=status,
                categories=categories,
                tags=tags,
                featured_image_id=image_id,
                slug=slug,
            )

            logger.info(f"✅ Notícia com imagem publicada (ID: {post.get('id')})")
            return post

        except Exception as e:
            logger.error(f"❌ Erro ao publicar notícia com imagem: {str(e)}")
            raise

    def publish_structured_news(
        self,
        title: str,
        sections: List[Dict],
        excerpt: str = "",
        status: str = DEFAULT_POST_STATUS,
        categories: Optional[List[int]] = None,
        tags: Optional[List[int]] = None,
        deduplication_key: Optional[str] = None,
    ) -> Dict:
        """
        Publica notícia estruturada com múltiplas seções.

        Args:
            title: Título da notícia
            sections: Lista de seções com tipo e conteúdo
            excerpt: Resumo
            status: Status do post
            categories: IDs de categorias

        Returns:
            Dados do post criado

        Example:
            >>> agent = NewsAutomationAgent()
            >>> sections = [
            ...     {'type': 'heading', 'content': 'Introdução', 'level': 2},
            ...     {'type': 'text', 'content': 'Primeiro parágrafo'},
            ...     {'type': 'text', 'content': 'Segundo parágrafo'},
            ... ]
            >>> post = agent.publish_structured_news(
            ...     title="Notícia Estruturada",
            ...     sections=sections
            ... )
        """
        logger.info(f"📰 Publicando notícia estruturada: {title}")

        normalized_sections = []
        for section in sections:
            normalized = dict(section)
            if normalized.get("type", "").lower() == "image":
                image_id = normalized.get("image_id")
                if image_id and not normalized.get("image_url"):
                    media = self.wp_api.get_media(image_id)
                    normalized["image_url"] = media.get("source_url", "")
            normalized_sections.append(normalized)

        slug = self._slug_for_key(deduplication_key)
        if slug:
            existing = self.wp_api.find_post_by_slug(slug)
            if existing:
                existing["_deduplicated"] = True
                return existing

        processed = self.news_processor.process_news_with_multiple_images(
            title=title,
            sections=normalized_sections,
            excerpt=excerpt,
        )

        post = self.wp_api.create_post(
            title=title,
            content=processed["content"],
            excerpt=processed["excerpt"],
            status=status,
            categories=categories,
            tags=tags,
            slug=slug,
        )

        logger.info(f"✅ Notícia estruturada publicada (ID: {post.get('id')})")
        return post

    def publish_batch_news(self, news_list: List[Dict]) -> List[Dict]:
        """
        Publica múltiplas notícias em lote.

        Args:
            news_list: Lista de dicionários com dados das notícias.
                      Cada um deve conter: title, content, (opcionais)
                      excerpt, status, image_path, categories

        Returns:
            Lista de posts criados

        Example:
            >>> agent = NewsAutomationAgent()
            >>> news = [
            ...     {'title': 'Notícia 1', 'content': '<p>Conteúdo 1</p>'},
            ...     {'title': 'Notícia 2', 'content': '<p>Conteúdo 2</p>'}
            ... ]
            >>> posts = agent.publish_batch_news(news)
            >>> print(f"{len(posts)} notícias publicadas")
        """
        logger.info(f"📰 Publicando lote de {len(news_list)} notícias")
        results = []

        for idx, news in enumerate(news_list, 1):
            try:
                logger.info(f"[{idx}/{len(news_list)}] Processando: {news.get('title')}")

                if news.get("image_path"):
                    post = self.publish_news_with_image(
                        title=news["title"],
                        content=news["content"],
                        image_path=news["image_path"],
                        image_alt=news.get("image_alt", ""),
                        excerpt=news.get("excerpt", ""),
                        status=news.get("status", DEFAULT_POST_STATUS),
                        categories=news.get("categories"),
                        tags=news.get("tags"),
                        deduplication_key=news.get("deduplication_key"),
                    )
                else:
                    post = self.publish_simple_news(
                        title=news["title"],
                        content=news["content"],
                        excerpt=news.get("excerpt", ""),
                        status=news.get("status", DEFAULT_POST_STATUS),
                        categories=news.get("categories"),
                        tags=news.get("tags"),
                        deduplication_key=news.get("deduplication_key"),
                        update_existing=news.get("update_existing", False),
                    )

                results.append(post)

            except Exception as e:
                logger.error(f"❌ Erro ao publicar notícia {idx}: {str(e)}")
                results.append({"error": str(e), "title": news.get("title")})

        logger.info(f"✅ Lote concluído: {len([r for r in results if 'id' in r])} notícias publicadas")
        return results

    def update_news(
        self,
        post_id: int,
        title: Optional[str] = None,
        content: Optional[str] = None,
        status: Optional[str] = None,
    ) -> Dict:
        """
        Atualiza uma notícia existente.

        Args:
            post_id: ID do post
            title: Novo título
            content: Novo conteúdo
            status: Novo status

        Returns:
            Dados do post atualizado
        """
        logger.info(f"📝 Atualizando notícia ID: {post_id}")

        # Formata conteúdo se fornecido
        formatted_content = (
            self.formatter.convert_html_to_gutenberg(content) if content else None
        )

        post = self.wp_api.update_post(
            post_id=post_id,
            title=title,
            content=formatted_content,
            status=status,
        )

        logger.info(f"✅ Notícia atualizada (ID: {post_id})")
        return post

    def list_categories(self) -> List[Dict]:
        """Obtém lista de categorias disponíveis."""
        logger.info("📂 Obtendo categorias...")
        categories = self.wp_api.get_categories()
        for cat in categories:
            print(f"  - {cat['name']} (ID: {cat['id']})")
        return categories

    def list_tags(self) -> List[Dict]:
        """Obtém lista de tags disponíveis."""
        logger.info("🏷️  Obtendo tags...")
        tags = self.wp_api.get_tags()
        for tag in tags:
            print(f"  - {tag['name']} (ID: {tag['id']})")
        return tags

    def test_connection(self) -> bool:
        """
        Testa a conexão com o WordPress.

        Returns:
            True se conectado, False caso contrário
        """
        try:
            logger.info("🧪 Testando conexão com WordPress...")
            categories = self.wp_api.get_categories()
            logger.info(f"✅ Conexão bem-sucedida! ({len(categories)} categorias encontradas)")
            return True
        except Exception as e:
            logger.error(f"❌ Erro na conexão: {str(e)}")
            return False
