"""
Módulo para processamento de conteúdo e formatação para blocos Gutenberg.
Converte conteúdo de diferentes fontes para blocos HTML compatíveis com WordPress.
"""

import re
from typing import Dict, List, Optional
from html import escape, unescape
import logging

logger = logging.getLogger(__name__)


class GutenbergFormatter:
    """Converte conteúdo em blocos HTML compatíveis com Gutenberg."""

    @staticmethod
    def create_paragraph(text: str) -> str:
        """
        Cria um bloco de parágrafo Gutenberg.

        Args:
            text: Texto do parágrafo

        Returns:
            HTML do bloco de parágrafo

        Example:
            >>> fmt = GutenbergFormatter()
            >>> html = fmt.create_paragraph("Olá mundo")
            >>> "<p>Olá mundo</p>" in html
            True
        """
        escaped_text = escape(text)
        return f'<!-- wp:paragraph -->\n<p>{escaped_text}</p>\n<!-- /wp:paragraph -->\n'

    @staticmethod
    def create_heading(text: str, level: int = 2) -> str:
        """
        Cria um bloco de cabeçalho Gutenberg.

        Args:
            text: Texto do cabeçalho
            level: Nível do cabeçalho (1-6)

        Returns:
            HTML do bloco de cabeçalho
        """
        if level < 1 or level > 6:
            level = 2
        escaped_text = escape(text)
        return (
            f'<!-- wp:heading {{"level":{level}}} -->\n'
            f'<h{level} class="wp-block-heading">{escaped_text}</h{level}>\n'
            f'<!-- /wp:heading -->\n'
        )

    @staticmethod
    def create_image(
        image_id: int,
        alt_text: str = "",
        caption: str = "",
        image_url: str = "",
    ) -> str:
        """
        Cria um bloco de imagem Gutenberg.

        Args:
            image_id: ID da imagem (obtido do upload)
            alt_text: Texto alternativo
            caption: Legenda da imagem
            image_url: URL pública retornada pela API de mídia do WordPress

        Returns:
            HTML do bloco de imagem
        """
        if not image_url:
            raise ValueError("image_url é obrigatório para gerar um bloco de imagem válido")

        alt_text = escape(alt_text)
        caption = escape(caption)
        image_url = escape(image_url, quote=True)
        return (
            f'<!-- wp:image {{"id":{image_id},"align":"center"}} -->\n'
            f'<figure class="wp-block-image aligncenter">'
            f'<img src="{image_url}" alt="{alt_text}" class="wp-image-{image_id}"/>'
            f'{"<figcaption>" + caption + "</figcaption>" if caption else ""}'
            f'</figure>\n'
            f'<!-- /wp:image -->\n'
        )

    @staticmethod
    def create_quote(text: str, author: str = "") -> str:
        """
        Cria um bloco de citação Gutenberg.

        Args:
            text: Texto da citação
            author: Autor da citação

        Returns:
            HTML do bloco de citação
        """
        escaped_text = escape(text)
        escaped_author = escape(author)
        cite = f"<cite>{escaped_author}</cite>" if author else ""
        return (
            f'<!-- wp:quote -->\n'
            f'<blockquote class="wp-block-quote">'
            f'<p>{escaped_text}</p>'
            f'{cite}'
            f'</blockquote>\n'
            f'<!-- /wp:quote -->\n'
        )

    @staticmethod
    def create_list(items: List[str], ordered: bool = False) -> str:
        """
        Cria um bloco de lista Gutenberg.

        Args:
            items: Lista de itens
            ordered: True para lista numerada, False para lista com bullets

        Returns:
            HTML do bloco de lista
        """
        tag = "ol" if ordered else "ul"
        block_name = "list"
        block_attributes = ' {"ordered":true}' if ordered else ""
        items_html = "".join([f"<li>{escape(item)}</li>\n" for item in items])
        return (
            f'<!-- wp:{block_name}{block_attributes} -->\n'
            f'<{tag} class="wp-block-list">{items_html}</{tag}>\n'
            f'<!-- /wp:{block_name} -->\n'
        )

    @staticmethod
    def create_button(
        text: str,
        url: str,
        background_color: str = "#e3a90b",
        text_color: str = "#ffffff",
    ) -> str:
        """Cria um botão nativo do Gutenberg com cores explícitas."""
        escaped_text = escape(text.strip())
        escaped_url = escape(url.strip(), quote=True)
        background_color = escape(background_color, quote=True)
        text_color = escape(text_color, quote=True)
        return (
            '<!-- wp:buttons -->\n'
            '<div class="wp-block-buttons">'
            '<!-- wp:button {"style":{"color":{"background":"'
            f'{background_color}","text":"{text_color}"'
            '}}} -->\n'
            '<div class="wp-block-button">'
            '<a class="wp-block-button__link has-text-color has-background '
            f'wp-element-button" href="{escaped_url}" '
            f'style="color:{text_color};background-color:{background_color}">'
            f'{escaped_text}</a></div>\n'
            '<!-- /wp:button --></div>\n'
            '<!-- /wp:buttons -->\n'
        )

    @staticmethod
    def _convert_uagb_buttons(content: str) -> str:
        """Converte o HTML legado do botão UAGB em um botão Gutenberg nativo."""
        pattern = re.compile(
            r'<div\b[^>]*class=["\'][^"\']*wp-block-uagb-buttons\b[^"\']*["\'][^>]*>'
            r'.*?</a>\s*</div>\s*</div>\s*</div>\s*</div>',
            flags=re.DOTALL | re.IGNORECASE,
        )

        def replace(match: re.Match) -> str:
            legacy_html = match.group(0)
            anchor = re.search(
                r'<a\b(?P<attrs>[^>]*)>(?P<label>.*?)</a>',
                legacy_html,
                flags=re.DOTALL | re.IGNORECASE,
            )
            if not anchor:
                return legacy_html
            href = re.search(
                r'href\s*=\s*(["\'])(?P<url>.*?)\1',
                anchor.group("attrs"),
                flags=re.DOTALL | re.IGNORECASE,
            )
            if not href:
                return legacy_html
            label = re.sub(r"<[^>]+>", "", anchor.group("label"))
            label = unescape(re.sub(r"\s+", " ", label).strip())
            return GutenbergFormatter.create_button(label, href.group("url"))

        return pattern.sub(replace, content)

    @staticmethod
    def create_code(code: str, language: str = "python") -> str:
        """
        Cria um bloco de código Gutenberg.

        Args:
            code: Código a exibir
            language: Linguagem de programação (python, javascript, etc)

        Returns:
            HTML do bloco de código
        """
        escaped_code = escape(code)
        return (
            f'<!-- wp:code {{"language":"{language}"}} -->\n'
            f'<pre class="wp-block-code"><code class="language-{language}">'
            f'{escaped_code}</code></pre>\n'
            f'<!-- /wp:code -->\n'
        )

    @staticmethod
    def create_separator() -> str:
        """Cria um bloco separador Gutenberg."""
        return '<!-- wp:separator -->\n<hr class="wp-block-separator"/>\n<!-- /wp:separator -->\n'

    @staticmethod
    def convert_html_to_gutenberg(html_content: str) -> str:
        """
        Converte HTML simples em blocos Gutenberg.

        Args:
            html_content: Conteúdo HTML

        Returns:
            Conteúdo formatado para Gutenberg

        Example:
            >>> fmt = GutenbergFormatter()
            >>> html = "<p>Parágrafo</p><h2>Título</h2>"
            >>> gutenberg = fmt.convert_html_to_gutenberg(html)
        """
        if not isinstance(html_content, str):
            raise TypeError("html_content deve ser uma string")

        content = html_content.strip()
        if not content:
            return ""

        # Conteúdo já serializado pelo Gutenberg não deve ser envolvido novamente.
        if re.search(r"<!--\s+wp:[\w/-]+", content, flags=re.IGNORECASE):
            return content

        # Texto puro vira um parágrafo. O HTML interno de entradas HTML é
        # preservado para não transformar <strong>, <a>, etc. em texto literal.
        if not re.search(r"<[^>]+>", content):
            return GutenbergFormatter.create_paragraph(content)

        content = GutenbergFormatter._convert_uagb_buttons(content)

        content = re.sub(
            r"<p\b[^>]*>(.*?)</p>",
            lambda m: (
                '<!-- wp:paragraph -->\n'
                f'<p>{m.group(1).strip()}</p>\n'
                '<!-- /wp:paragraph -->\n'
            ),
            content,
            flags=re.DOTALL | re.IGNORECASE,
        )

        content = re.sub(
            r"<h([1-6])\b[^>]*>(.*?)</h\1>",
            lambda m: (
                f'<!-- wp:heading {{"level":{m.group(1)}}} -->\n'
                f'<h{m.group(1)} class="wp-block-heading">'
                f'{m.group(2).strip()}</h{m.group(1)}>\n'
                '<!-- /wp:heading -->\n'
            ),
            content,
            flags=re.DOTALL | re.IGNORECASE,
        )

        content = re.sub(
            r"<(ul|ol)\b[^>]*>(.*?)</\1>",
            lambda m: (
                ('<!-- wp:list {"ordered":true} -->\n' if m.group(1).lower() == "ol" else '<!-- wp:list -->\n')
                +
                f'<{m.group(1).lower()} class="wp-block-list">'
                f'{m.group(2).strip()}</{m.group(1).lower()}>\n'
                '<!-- /wp:list -->\n'
            ),
            content,
            flags=re.DOTALL | re.IGNORECASE,
        )

        return content


class NewsProcessor:
    """Processador para converter notícias de diferentes fontes em posts WordPress."""

    def __init__(self):
        self.formatter = GutenbergFormatter()

    def process_news_article(
        self,
        title: str,
        content: str,
        excerpt: str = "",
        source: str = "",
        author: str = "",
        image_id: Optional[int] = None,
        image_alt: str = "",
        image_url: str = "",
    ) -> Dict[str, str]:
        """
        Processa um artigo de notícia para publicação no WordPress.

        Args:
            title: Título da notícia
            content: Conteúdo da notícia (pode ser HTML ou texto plano)
            excerpt: Resumo da notícia
            source: Fonte da notícia (nome do site)
            author: Autor da notícia
            image_id: ID da imagem para destaque
            image_alt: Texto alternativo da imagem

        Returns:
            Dicionário com campos para criar um post WordPress

        Example:
            >>> processor = NewsProcessor()
            >>> post_data = processor.process_news_article(
            ...     title="Breaking News",
            ...     content="<p>Conteúdo da notícia</p>",
            ...     excerpt="Resumo",
            ...     image_id=123,
            ...     image_url="https://example.com/image.jpg"
            ... )
            >>> '<!-- wp:image' in post_data['content']
            True
        """
        # Formata o conteúdo para Gutenberg
        formatted_content = self.formatter.convert_html_to_gutenberg(content)

        # Adiciona imagem em destaque se fornecida
        if image_id:
            image_block = self.formatter.create_image(
                image_id, alt_text=image_alt, caption="", image_url=image_url
            )
            formatted_content = image_block + formatted_content

        # Adiciona informações de fonte no final
        if source or author:
            formatted_content += self.formatter.create_separator()
            info_text = ""
            if author:
                info_text += f"Autor: {author}\n"
            if source:
                info_text += f"Fonte: {source}"
            formatted_content += self.formatter.create_paragraph(info_text)

        return {
            "title": title,
            "content": formatted_content,
            "excerpt": excerpt or title,
        }

    def process_news_with_multiple_images(
        self,
        title: str,
        sections: List[Dict],
        excerpt: str = "",
    ) -> Dict[str, str]:
        """
        Processa notícia com múltiplas seções e imagens.

        Args:
            title: Título da notícia
            sections: Lista de seções, cada uma com:
                - 'type': 'text', 'heading', 'image', 'quote', 'list'
                - 'content': conteúdo da seção
                - 'level' (opcional para heading): nível do cabeçalho
                - 'image_id' (para image): ID da imagem
            excerpt: Resumo da notícia

        Returns:
            Dicionário com campos para criar um post

        Example:
            >>> processor = NewsProcessor()
            >>> sections = [
            ...     {'type': 'text', 'content': 'Parágrafo inicial'},
            ...     {'type': 'heading', 'content': 'Seção', 'level': 2},
            ...     {'type': 'text', 'content': 'Mais texto'}
            ... ]
            >>> post = processor.process_news_with_multiple_images(
            ...     title="Notícia", sections=sections
            ... )
        """
        content = ""

        for section in sections:
            section_type = section.get("type", "text").lower()
            section_content = section.get("content", "")

            if section_type == "text":
                content += self.formatter.create_paragraph(section_content)

            elif section_type == "heading":
                level = section.get("level", 2)
                content += self.formatter.create_heading(section_content, level)

            elif section_type == "image":
                image_id = section.get("image_id")
                if image_id:
                    alt = section.get("alt", "")
                    caption = section.get("caption", "")
                    image_url = section.get("image_url", "")
                    content += self.formatter.create_image(
                        image_id, alt, caption, image_url=image_url
                    )

            elif section_type == "quote":
                author = section.get("author", "")
                content += self.formatter.create_quote(section_content, author)

            elif section_type == "list":
                items = section.get("items", [])
                ordered = section.get("ordered", False)
                content += self.formatter.create_list(items, ordered)

            elif section_type == "code":
                language = section.get("language", "python")
                content += self.formatter.create_code(section_content, language)

        return {
            "title": title,
            "content": content,
            "excerpt": excerpt or title,
        }


def create_simple_post_content(title: str, body: str) -> str:
    """
    Cria conteúdo simples de post com título e corpo.

    Args:
        title: Título do post (não é o título do WordPress)
        body: Corpo do post

    Returns:
        Conteúdo HTML formatado para Gutenberg

    Example:
        >>> content = create_simple_post_content("Introdução", "Texto do artigo")
    """
    formatter = GutenbergFormatter()
    html = formatter.create_heading(title, level=2)
    html += formatter.create_paragraph(body)
    return html
