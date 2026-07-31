"""
Utilitários e Helpers para o Agente de Automação.
Funções auxiliares para processar e formatar conteúdo.
"""

import re
from typing import List, Dict, Optional
from urllib.parse import urlparse, urljoin
from html import unescape
import logging

logger = logging.getLogger(__name__)


class ContentCleaner:
    """Ferramentas para limpar e processar conteúdo HTML."""

    @staticmethod
    def strip_html_tags(html: str) -> str:
        """
        Remove todas as tags HTML de um texto.

        Args:
            html: Texto com HTML

        Returns:
            Texto limpo

        Example:
            >>> text = ContentCleaner.strip_html_tags("<p>Hello <b>world</b></p>")
            >>> print(text)
            Hello world
        """
        # Remove tags
        text = re.sub(r"<[^>]+>", "", html)
        # Decodifica entidades HTML
        text = unescape(text)
        # Remove espaços extras
        text = re.sub(r"\s+", " ", text).strip()
        return text

    @staticmethod
    def extract_paragraphs(html: str) -> List[str]:
        """
        Extrai parágrafos de um HTML.

        Args:
            html: Conteúdo HTML

        Returns:
            Lista de parágrafos
        """
        # Encontra conteúdo dentro de tags <p>
        paragraphs = re.findall(r"<p[^>]*>(.*?)</p>", html, re.DOTALL)
        # Limpa cada parágrafo
        cleaned = [ContentCleaner.strip_html_tags(p) for p in paragraphs]
        # Remove vazios
        return [p for p in cleaned if p]

    @staticmethod
    def sanitize_html(html: str) -> str:
        """
        Remove HTML perigoso mas mantém tags seguras.

        Args:
            html: HTML potencialmente perigoso

        Returns:
            HTML seguro
        """
        if not isinstance(html, str):
            raise TypeError("html deve ser uma string")

        # Defesa local básica; o WordPress continua sendo a autoridade final de
        # sanitização conforme as permissões do usuário autenticado.
        html = re.sub(
            r"<(script|style|object|embed)\b[^>]*>.*?</\1\s*>",
            "",
            html,
            flags=re.DOTALL | re.IGNORECASE,
        )
        html = re.sub(
            r"\s+on\w+\s*=\s*(?:['\"][^'\"]*['\"]|[^\s>]+)",
            "",
            html,
            flags=re.IGNORECASE,
        )
        html = re.sub(
            r"\s+(href|src)\s*=\s*(['\"])\s*(?:javascript|data:text/html):.*?\2",
            "",
            html,
            flags=re.IGNORECASE | re.DOTALL,
        )
        html = re.sub(
            r"<iframe\b[^>]*>.*?</iframe\s*>",
            "",
            html,
            flags=re.DOTALL | re.IGNORECASE,
        )
        return html

    @staticmethod
    def truncate_text(text: str, max_length: int = 100) -> str:
        """
        Trunca texto com reticências.

        Args:
            text: Texto original
            max_length: Comprimento máximo

        Returns:
            Texto truncado
        """
        if len(text) <= max_length:
            return text
        return text[: max_length - 3] + "..."

    @staticmethod
    def extract_plain_text_excerpt(html: str, max_length: int = 200) -> str:
        """
        Extrai um resumo em texto plano do HTML.

        Args:
            html: Conteúdo HTML
            max_length: Comprimento máximo

        Returns:
            Resumo em texto plano
        """
        # Remove tags
        text = ContentCleaner.strip_html_tags(html)
        # Trunca
        return ContentCleaner.truncate_text(text, max_length)


class ReadabilityAnalyzer:
    """Fornece indicadores locais aproximados de legibilidade em português."""

    TRANSITION_PHRASES = {
        "além disso",
        "ainda assim",
        "assim",
        "como resultado",
        "contudo",
        "depois",
        "em primeiro lugar",
        "em seguida",
        "embora",
        "enquanto",
        "no entanto",
        "para começar",
        "por fim",
        "por isso",
        "portanto",
        "primeiramente",
    }

    @staticmethod
    def analyze(html: str) -> Dict:
        """Calcula frases com transição e tamanho médio das frases."""
        plain_text = ContentCleaner.strip_html_tags(html)
        sentences = [
            sentence.strip()
            for sentence in re.split(r"(?<=[.!?;])\s+", plain_text)
            if sentence.strip()
        ]
        transition_count = sum(
            any(phrase in sentence.casefold() for phrase in ReadabilityAnalyzer.TRANSITION_PHRASES)
            for sentence in sentences
        )
        words = re.findall(r"\b[\wÀ-ÿ]+\b", plain_text)
        sentence_count = len(sentences)
        return {
            "sentences": sentence_count,
            "words": len(words),
            "transition_sentences": transition_count,
            "transition_percentage": round(
                (transition_count / sentence_count * 100) if sentence_count else 0,
                1,
            ),
            "average_sentence_words": round(
                (len(words) / sentence_count) if sentence_count else 0,
                1,
            ),
        }


class URLValidator:
    """Validador de URLs e verificador de acessibilidade."""

    @staticmethod
    def is_valid_url(url: str) -> bool:
        """
        Verifica se URL é válida.

        Args:
            url: URL a validar

        Returns:
            True se válida
        """
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False

    @staticmethod
    def normalize_url(url: str, base_url: str = "") -> str:
        """
        Normaliza URL relativa para absoluta.

        Args:
            url: URL relativa ou absoluta
            base_url: URL base para resolver relativos

        Returns:
            URL absoluta normalizada

        Example:
            >>> URLValidator.normalize_url("/images/photo.jpg", "https://example.com")
            'https://example.com/images/photo.jpg'
        """
        if URLValidator.is_valid_url(url):
            return url

        if base_url and URLValidator.is_valid_url(base_url):
            return urljoin(base_url, url)

        return url

    @staticmethod
    def extract_domain(url: str) -> str:
        """
        Extrai domínio de uma URL.

        Args:
            url: URL completa

        Returns:
            Domínio

        Example:
            >>> URLValidator.extract_domain("https://www.example.com/path")
            'www.example.com'
        """
        try:
            return urlparse(url).netloc
        except:
            return ""


class TextFormatter:
    """Formatação de texto para diferentes contextos."""

    @staticmethod
    def capitalize_title(title: str) -> str:
        """
        Formata título com capitalização correta.

        Args:
            title: Título original

        Returns:
            Título formatado
        """
        # Palavras que não devem ser capitalizadas
        skip_words = {"a", "an", "and", "as", "at", "but", "by", "for", "if",
                      "in", "nor", "of", "or", "so", "the", "to", "with"}

        words = title.lower().split()
        result = []

        for idx, word in enumerate(words):
            if idx == 0 or word not in skip_words:
                result.append(word.capitalize())
            else:
                result.append(word)

        return " ".join(result)

    @staticmethod
    def create_slug(text: str) -> str:
        """
        Cria slug (URL-friendly) de um texto.

        Args:
            text: Texto original

        Returns:
            Slug

        Example:
            >>> TextFormatter.create_slug("Minha Notícia Importante!")
            'minha-noticia-importante'
        """
        # Remove acentos (simplificado)
        import unicodedata

        nfkd = unicodedata.normalize("NFKD", text)
        text = "".join([c for c in nfkd if not unicodedata.combining(c)])

        # Remove caracteres especiais e converte em minúsculas
        text = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
        return text

    @staticmethod
    def highlight_keywords(text: str, keywords: List[str]) -> str:
        """
        Destaca palavras-chave em texto com tags <mark>.

        Args:
            text: Texto original
            keywords: Lista de palavras para destacar

        Returns:
            Texto com palavras destacadas
        """
        result = text
        for keyword in keywords:
            pattern = f"(?i)\\b{re.escape(keyword)}\\b"
            result = re.sub(pattern, f"<mark>{keyword}</mark>", result)
        return result


class ImageProcessor:
    """Processador de imagens e validação."""

    @staticmethod
    def get_image_info(file_path: str) -> Dict:
        """
        Obtém informações sobre uma imagem.

        Args:
            file_path: Caminho do arquivo

        Returns:
            Dicionário com informações da imagem

        Example:
            >>> info = ImageProcessor.get_image_info("arquivo-inexistente.jpg")
            >>> info['error']
            'Arquivo não encontrado'
        """
        import os
        from pathlib import Path

        if not os.path.exists(file_path):
            return {"error": "Arquivo não encontrado"}

        file_size = os.path.getsize(file_path)
        file_name = os.path.basename(file_path)
        file_ext = Path(file_path).suffix.lower()

        return {
            "name": file_name,
            "extension": file_ext,
            "size_bytes": file_size,
            "size_kb": round(file_size / 1024, 2),
            "size_mb": round(file_size / (1024 * 1024), 2),
            "path": file_path,
        }

    @staticmethod
    def is_valid_image_format(file_path: str) -> bool:
        """
        Verifica se arquivo é uma imagem válida.

        Args:
            file_path: Caminho do arquivo

        Returns:
            True se é imagem válida
        """
        valid_formats = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp"}
        file_ext = os.path.splitext(file_path)[1].lower()
        return file_ext in valid_formats

    @staticmethod
    def get_image_dimensions(file_path: str) -> Dict:
        """
        Obtém dimensões de uma imagem.

        Args:
            file_path: Caminho do arquivo

        Returns:
            Dicionário com width e height
        """
        try:
            from PIL import Image

            with Image.open(file_path) as img:
                return {"width": img.width, "height": img.height}
        except ImportError:
            logger.warning("PIL/Pillow não instalado. Não é possível obter dimensões.")
            return {"error": "PIL não disponível"}
        except Exception as e:
            return {"error": str(e)}


class CSVProcessor:
    """Processador de CSV para importação em lote."""

    @staticmethod
    def parse_csv_to_posts(csv_file: str) -> List[Dict]:
        """
        Converte CSV em lista de posts.

        CSV esperado com colunas:
        title, content, excerpt, categories, tags, status

        Args:
            csv_file: Caminho do arquivo CSV

        Returns:
            Lista de dicionários de posts

        Example:
            >>> posts = CSVProcessor.parse_csv_to_posts("noticias.csv")  # doctest: +SKIP
        """
        try:
            import csv

            posts = []
            with open(csv_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    post = {
                        "title": row.get("title", ""),
                        "content": row.get("content", ""),
                        "excerpt": row.get("excerpt", ""),
                        "status": row.get("status", "draft") or "draft",
                    }

                    if row.get("categories"):
                        post["categories"] = [
                            int(x.strip())
                            for x in row["categories"].split(",")
                            if x.strip().isdigit()
                        ]

                    if row.get("tags"):
                        post["tags"] = [
                            int(x.strip())
                            for x in row["tags"].split(",")
                            if x.strip().isdigit()
                        ]

                    posts.append(post)

            logger.info(f"✓ {len(posts)} posts importados do CSV")
            return posts

        except Exception as e:
            logger.error(f"❌ Erro ao processar CSV: {str(e)}")
            return []

    @staticmethod
    def create_csv_template(output_file: str = "posts_template.csv"):
        """
        Cria arquivo CSV template.

        Args:
            output_file: Nome do arquivo a criar
        """
        import csv

        headers = [
            "title",
            "content",
            "excerpt",
            "categories",
            "tags",
            "status",
        ]

        with open(output_file, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(headers)
            # Exemplo
            writer.writerow([
                "Minha Notícia",
                "<p>Conteúdo aqui</p>",
                "Resumo",
                "1,2",
                "5,10",
                "draft",
            ])

        logger.info(f"✓ Template criado: {output_file}")


# Importação necessária para funções
import os


def demo_utilities():
    """Demonstra o uso dos utilitários."""
    print("\n" + "="*60)
    print("DEMONSTRAÇÃO DE UTILITÁRIOS")
    print("="*60)

    # ContentCleaner
    print("\n1️⃣  ContentCleaner:")
    html = "<p>Olá <b>mundo</b>!</p>"
    print(f"  Original: {html}")
    print(f"  Limpo: {ContentCleaner.strip_html_tags(html)}")

    # URLValidator
    print("\n2️⃣  URLValidator:")
    url = "https://example.com/path"
    print(f"  URL válida? {URLValidator.is_valid_url(url)}")
    print(f"  Domínio: {URLValidator.extract_domain(url)}")

    # TextFormatter
    print("\n3️⃣  TextFormatter:")
    title = "my important news title"
    print(f"  Original: {title}")
    print(f"  Formatado: {TextFormatter.capitalize_title(title)}")
    print(f"  Slug: {TextFormatter.create_slug(title)}")

    # ImageProcessor
    print("\n4️⃣  ImageProcessor:")
    print("  (Testando com arquivo existente)")

    # CSVProcessor
    print("\n5️⃣  CSVProcessor:")
    print("  Criando template...")
    CSVProcessor.create_csv_template()


if __name__ == "__main__":
    demo_utilities()
