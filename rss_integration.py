"""
Integração com RSS Feed.
Exemplo de como integrar o agente com fontes RSS externas.
"""

import logging
import feedparser
import hashlib
import json
from pathlib import Path
from typing import Any, Callable, List, Dict, Optional
from automation_agent import NewsAutomationAgent
from config import DEFAULT_POST_STATUS, RSS_STATE_FILE
from utils import ContentCleaner

logger = logging.getLogger(__name__)


class RSSIntegration:
    """Integra o agente de automação com feeds RSS."""

    def __init__(
        self,
        agent: Optional[NewsAutomationAgent] = None,
        state_file: str = RSS_STATE_FILE,
        feed_parser: Callable[[str], Any] = feedparser.parse,
    ):
        """Inicializa a integração RSS."""
        self.agent = agent or NewsAutomationAgent()
        self.state_file = Path(state_file)
        self.feed_parser = feed_parser
        self.processed_entries = self._load_state()

    def _load_state(self) -> set:
        if not self.state_file.exists():
            return set()
        try:
            data = json.loads(self.state_file.read_text(encoding="utf-8"))
            return set(data.get("processed_entries", []))
        except (OSError, json.JSONDecodeError, TypeError):
            logger.warning("Estado do RSS inválido; iniciando um estado vazio")
            return set()

    def _save_state(self) -> None:
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.state_file.with_suffix(self.state_file.suffix + ".tmp")
        temporary.write_text(
            json.dumps(
                {"processed_entries": sorted(self.processed_entries)},
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        temporary.replace(self.state_file)

    @staticmethod
    def _entry_key(entry: Dict) -> str:
        identity = (
            entry.get("id")
            or entry.get("link")
            or f"{entry.get('title', '')}|{entry.get('published', '')}"
        )
        return hashlib.sha256(identity.encode("utf-8")).hexdigest()

    def fetch_feed(self, feed_url: str, max_entries: int = 10) -> List[Dict]:
        """
        Busca notícias de um feed RSS.

        Args:
            feed_url: URL do feed RSS
            max_entries: Número máximo de entradas a buscar

        Returns:
            Lista de notícias processadas

        Example:
            >>> rss = RSSIntegration()
            >>> entries = rss.fetch_feed("https://example.com/feed.xml")
        """
        logger.info(f"📡 Buscando feed RSS: {feed_url}")

        try:
            feed = self.feed_parser(feed_url)

            if feed.bozo:
                logger.warning(f"⚠️  Feed pode conter erros: {feed.bozo_exception}")

            entries = []
            for entry in feed.entries[:max_entries]:
                processed = {
                    "title": entry.get("title", "Sem título"),
                    "content": entry.get("summary", entry.get("description", "")),
                    "link": entry.get("link", ""),
                    "published": entry.get("published", ""),
                    "author": entry.get("author", ""),
                    "id": entry.get("id", entry.get("guid", "")),
                }
                entries.append(processed)

            logger.info(f"✓ {len(entries)} entradas encontradas no feed")
            return entries

        except Exception as e:
            logger.error(f"❌ Erro ao buscar feed: {str(e)}")
            raise

    def publish_from_feed(
        self,
        feed_url: str,
        max_entries: int = 5,
        status: str = DEFAULT_POST_STATUS,
        categories: List[int] = None,
    ) -> List[Dict]:
        """
        Busca notícias de um feed RSS e publica no WordPress.

        Args:
            feed_url: URL do feed RSS
            max_entries: Número máximo de notícias
            status: Status do post (draft, publish)
            categories: IDs de categorias

        Returns:
            Lista de posts criados

        Example:
            >>> rss = RSSIntegration()
            >>> posts = rss.publish_from_feed(
            ...     feed_url="https://g1.globo.com/feed",
            ...     max_entries=5,
            ...     status="publish"
            ... )
        """
        logger.info(f"📰 Publicando notícias do feed RSS")

        entries = self.fetch_feed(feed_url, max_entries)
        results = []

        for idx, entry in enumerate(entries, 1):
            try:
                logger.info(f"[{idx}/{len(entries)}] {entry['title']}")

                entry_key = self._entry_key(entry)
                if entry_key in self.processed_entries:
                    logger.info(f"  ⏭️  Já processada")
                    continue

                post = self.agent.publish_simple_news(
                    title=entry["title"],
                    content=ContentCleaner.sanitize_html(entry["content"]),
                    excerpt=entry["title"][:100],
                    status=status,
                    categories=categories,
                    deduplication_key=f"rss:{entry_key}",
                )

                self.processed_entries.add(entry_key)
                self._save_state()
                results.append(post)

                logger.info(f"  ✓ Post ID: {post.get('id')}")

            except Exception as e:
                logger.error(f"  ❌ Erro: {str(e)}")
                results.append({"error": str(e), "title": entry["title"]})

        return results

    def publish_multiple_feeds(
        self,
        feed_urls: List[str],
        max_per_feed: int = 5,
        status: str = DEFAULT_POST_STATUS,
    ) -> Dict[str, List]:
        """
        Publica notícias de múltiplos feeds RSS.

        Args:
            feed_urls: Lista de URLs de feeds
            max_per_feed: Máximo de posts por feed
            status: Status dos posts

        Returns:
            Dicionário com resultados por feed

        Example:
            >>> rss = RSSIntegration()
            >>> feeds = [
            ...     "https://g1.globo.com/feed",
            ...     "https://www.uol.com.br/feed",
            ...     "https://www.bbc.com/feed"
            ... ]
            >>> results = rss.publish_multiple_feeds(feeds, max_per_feed=3)
        """
        logger.info(f"📡 Processando {len(feed_urls)} feeds RSS")

        all_results = {}

        for feed_url in feed_urls:
            try:
                logger.info(f"\n📰 Processando: {feed_url}")
                results = self.publish_from_feed(
                    feed_url=feed_url,
                    max_entries=max_per_feed,
                    status=status,
                )
                all_results[feed_url] = results

            except Exception as e:
                logger.error(f"Erro ao processar feed: {str(e)}")
                all_results[feed_url] = [{"error": str(e)}]

        return all_results


def example_single_feed():
    """Exemplo: Publicar de um único feed RSS."""
    print("\n" + "="*60)
    print("Exemplo 1: Publicar de um Feed RSS")
    print("="*60)

    rss = RSSIntegration()

    # Exemplo com um feed real (Você precisa de feedparser instalado)
    try:
        # Feed de notícias de tecnologia
        posts = rss.publish_from_feed(
            feed_url="https://www.techcrunch.com/feed/",
            max_entries=3,
            status="draft",  # Use "publish" para publicar imediatamente
        )

        print(f"\n✅ {len(posts)} posts criados a partir do RSS")

    except ImportError:
        print("⚠️  feedparser não instalado. Use: pip install feedparser")
    except Exception as e:
        print(f"❌ Erro: {str(e)}")


def example_multiple_feeds():
    """Exemplo: Publicar de múltiplos feeds RSS."""
    print("\n" + "="*60)
    print("Exemplo 2: Publicar de Múltiplos Feeds")
    print("="*60)

    rss = RSSIntegration()

    # Lista de feeds
    feeds = [
        "https://www.tecmundo.com.br/feed",
        "https://www.infomoney.com.br/rss/mercados/",
        "https://feeds.bloomberg.com/news/feed.rss",
    ]

    try:
        results = rss.publish_multiple_feeds(
            feed_urls=feeds,
            max_per_feed=3,
            status="draft",
        )

        print("\n📊 RESUMO DOS RESULTADOS:")
        total_posts = 0
        for feed_url, posts in results.items():
            success = len([p for p in posts if "id" in p])
            total_posts += success
            print(f"\n{feed_url}:")
            print(f"  ✓ {success} posts criados")
            if any("error" in p for p in posts):
                print(f"  ✗ Alguns posts falharam")

        print(f"\n✅ Total: {total_posts} posts publicados")

    except ImportError:
        print("⚠️  feedparser não instalado. Use: pip install feedparser")
    except Exception as e:
        print(f"❌ Erro: {str(e)}")


def main():
    """Menu principal para exemplos de RSS."""
    print("\n" + "="*60)
    print("📡 INTEGRAÇÃO RSS COM AGENTE DE AUTOMAÇÃO")
    print("="*60)
    print("\nEscolha um exemplo:")
    print("1. Publicar de um feed RSS")
    print("2. Publicar de múltiplos feeds")
    print("q. Sair")

    choice = input("\nOpção: ").strip().lower()

    if choice == "1":
        example_single_feed()
    elif choice == "2":
        example_multiple_feeds()
    elif choice != "q":
        print("❌ Opção inválida!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Execução interrompida.")
    except Exception as e:
        logger.error(f"❌ Erro: {str(e)}")
