"""
Módulo para interação com a WP-REST API.
Fornece métodos para criar posts, fazer upload de mídia e gerenciar categorias/tags.
"""

import requests
import logging
import mimetypes
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from requests.auth import HTTPBasicAuth
import time

from config import (
    WORDPRESS_USER,
    WORDPRESS_APP_PASSWORD,
    POSTS_ENDPOINT,
    MEDIA_ENDPOINT,
    CATEGORIES_ENDPOINT,
    TAGS_ENDPOINT,
    API_TIMEOUT,
    API_RETRY_COUNT,
    MAX_IMAGE_SIZE,
    ALLOWED_POST_STATUSES,
    validate_config,
)

logger = logging.getLogger(__name__)


class WordPressAPI:
    """Classe para gerenciar interações com a WP-REST API."""

    def __init__(self):
        """Inicializa a autenticação e configurações da API."""
        validate_config()
        self.auth = HTTPBasicAuth(WORDPRESS_USER, WORDPRESS_APP_PASSWORD)
        self.headers = {
            "Accept": "application/json",
            "User-Agent": "postAutomation/1.0",
        }
        self.timeout = API_TIMEOUT
        self.session = requests.Session()
        self.session.auth = self.auth
        self.session.headers.update(self.headers)

    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Optional[Dict] = None,
        files: Optional[Dict] = None,
        params: Optional[Dict] = None,
        retry: int = 0,
    ) -> Union[Dict, List]:
        """
        Realiza uma requisição HTTP com tratamento de erros e retry.

        Args:
            method: GET, POST, PUT, DELETE
            endpoint: URL do endpoint
            data: Dados JSON a enviar
            files: Arquivos para upload
            retry: Contador de tentativas

        Returns:
            Response JSON

        Raises:
            Exception: Se a requisição falhar após todas as tentativas
        """
        try:
            method = method.upper()
            if method not in {"GET", "POST", "PUT", "DELETE"}:
                raise ValueError(f"Método HTTP não suportado: {method}")

            response = self.session.request(
                method,
                endpoint,
                json=None if files else data,
                data=data if files else None,
                files=files,
                params=params,
                timeout=self.timeout,
            )

            response.raise_for_status()
            return response.json() if response.content else {}

        except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
            logger.error(f"Falha transitória na requisição: {endpoint}")
            # POST não é repetido automaticamente: a operação pode ter sido
            # concluída no servidor antes da conexão cair, gerando duplicatas.
            if method in {"GET", "PUT", "DELETE"} and retry < API_RETRY_COUNT:
                logger.info(f"Tentativa {retry + 1}/{API_RETRY_COUNT}...")
                time.sleep(2 ** retry)  # Backoff exponencial
                return self._make_request(
                    method, endpoint, data, files, params, retry + 1
                )
            raise

        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 401:
                logger.error("❌ Autenticação falhou. Verifique credenciais.")
                raise Exception("Autenticação falhou") from e
            elif e.response.status_code == 403:
                logger.error("❌ Permissão negada. Usuário sem permissão.")
                raise Exception("Permissão negada") from e
            elif e.response.status_code >= 500:
                if method in {"GET", "PUT", "DELETE"} and retry < API_RETRY_COUNT:
                    logger.warning(f"Erro servidor. Tentativa {retry + 1}/{API_RETRY_COUNT}...")
                    time.sleep(2 ** retry)
                    return self._make_request(
                        method, endpoint, data, files, params, retry + 1
                    )
            logger.error(f"Erro HTTP {e.response.status_code}: {e.response.text}")
            raise

        except requests.exceptions.RequestException as e:
            logger.error(f"Erro na requisição: {str(e)}")
            raise

    def create_post(
        self,
        title: str,
        content: str,
        excerpt: str = "",
        status: str = "draft",
        categories: Optional[List[int]] = None,
        tags: Optional[List[int]] = None,
        featured_image_id: Optional[int] = None,
        slug: Optional[str] = None,
        meta: Optional[Dict[str, Any]] = None,
    ) -> Dict:
        """
        Cria um novo post no WordPress.

        Args:
            title: Título do post
            content: Conteúdo HTML do post (com blocos Gutenberg)
            excerpt: Resumo do post
            status: Status do post (draft, publish, pending, private)
            categories: Lista de IDs de categorias
            tags: Lista de IDs de tags
            featured_image_id: ID da imagem em destaque

        Returns:
            Resposta com dados do post criado

        Example:
            >>> api = WordPressAPI()
            >>> post = api.create_post(
            ...     title="Meu Post",
            ...     content="<p>Conteúdo</p>",
            ...     status="publish"
            ... )
            >>> print(post['id'])  # ID do post criado
        """
        if not isinstance(title, str) or not title.strip():
            raise ValueError("title é obrigatório")
        if not isinstance(content, str):
            raise TypeError("content deve ser uma string")
        if status not in ALLOWED_POST_STATUSES:
            raise ValueError(f"Status de post inválido: {status}")
        for field_name, values in (("categories", categories), ("tags", tags)):
            if values is not None and (
                not isinstance(values, list)
                or any(not isinstance(value, int) for value in values)
            ):
                raise TypeError(f"{field_name} deve ser uma lista de IDs inteiros")

        payload = {
            "title": title,
            "content": content,
            "excerpt": excerpt,
            "status": status,
        }

        if categories:
            payload["categories"] = categories
        if tags:
            payload["tags"] = tags
        if featured_image_id:
            payload["featured_media"] = featured_image_id
        if slug:
            payload["slug"] = slug
        if meta:
            payload["meta"] = meta

        logger.info(f"Criando post: '{title}' (status: {status})")
        result = self._make_request("POST", POSTS_ENDPOINT, data=payload)

        logger.info(f"✓ Post criado com ID: {result.get('id')}")
        return result

    def upload_media(
        self, file_path: str, title: str = "", description: str = ""
    ) -> Dict:
        """
        Faz upload de uma imagem para a mídia do WordPress.

        Args:
            file_path: Caminho local do arquivo
            title: Título da mídia
            description: Descrição da mídia

        Returns:
            Resposta com dados da mídia (incluindo ID)

        Raises:
            FileNotFoundError: Se o arquivo não existir
            ValueError: Se o arquivo exceder tamanho máximo

        Example:
            >>> api = WordPressAPI()
            >>> media = api.upload_media("imagem.jpg", title="Minha Imagem")
            >>> print(media['id'])  # ID da imagem
        """
        path = Path(file_path)
        if not path.is_file():
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")

        file_size = path.stat().st_size
        if file_size > MAX_IMAGE_SIZE:
            raise ValueError(
                f"Arquivo muito grande ({file_size} bytes). "
                f"Máximo permitido: {MAX_IMAGE_SIZE} bytes"
            )

        logger.info(f"Fazendo upload de mídia: {file_path}")

        mime_type = mimetypes.guess_type(path.name)[0]
        if not mime_type or not mime_type.startswith("image/"):
            raise ValueError(f"Formato de imagem não suportado: {path.suffix}")

        metadata = {"title": title or path.stem}
        if description:
            metadata["description"] = description
            metadata["alt_text"] = description

        with path.open("rb") as file_handle:
            files = {"file": (path.name, file_handle, mime_type)}
            result = self._make_request(
                "POST", MEDIA_ENDPOINT, data=metadata, files=files
            )

        logger.info(f"✓ Mídia enviada com ID: {result.get('id')}")
        return result

    def _get_all(self, endpoint: str) -> List[Dict]:
        """Busca uma coleção paginada da API do WordPress."""
        page = 1
        results: List[Dict] = []
        while True:
            try:
                batch = self._make_request(
                    "GET", endpoint, params={"per_page": 100, "page": page}
                )
            except requests.exceptions.HTTPError as error:
                if page > 1 and error.response.status_code == 400:
                    break
                raise
            if not isinstance(batch, list):
                raise TypeError("A API retornou uma coleção em formato inesperado")
            results.extend(batch)
            if len(batch) < 100:
                break
            page += 1
        return results

    def get_categories(self) -> List[Dict]:
        """
        Obtém a lista de todas as categorias.

        Returns:
            Lista de categorias com ID, nome e slug

        Example:
            >>> api = WordPressAPI()
            >>> categorias = api.get_categories()
            >>> for cat in categorias:
            ...     print(f"{cat['name']} (ID: {cat['id']})")
        """
        logger.info("Obtendo categorias...")
        result = self._get_all(CATEGORIES_ENDPOINT)
        logger.info(f"✓ {len(result)} categorias encontradas")
        return result

    def get_tags(self) -> List[Dict]:
        """
        Obtém a lista de todas as tags.

        Returns:
            Lista de tags com ID, nome e slug

        Example:
            >>> api = WordPressAPI()
            >>> tags = api.get_tags()
            >>> for tag in tags:
            ...     print(f"{tag['name']} (ID: {tag['id']})")
        """
        logger.info("Obtendo tags...")
        result = self._get_all(TAGS_ENDPOINT)
        logger.info(f"✓ {len(result)} tags encontradas")
        return result

    def get_post(self, post_id: int) -> Dict:
        """
        Obtém informações de um post específico.

        Args:
            post_id: ID do post

        Returns:
            Dados do post
        """
        logger.info(f"Obtendo post ID: {post_id}")
        result = self._make_request("GET", f"{POSTS_ENDPOINT}/{post_id}")
        return result

    def get_media(self, media_id: int) -> Dict:
        """Obtém os dados de uma mídia, inclusive sua URL pública."""
        return self._make_request("GET", f"{MEDIA_ENDPOINT}/{media_id}")

    def find_post_by_slug(self, slug: str) -> Optional[Dict]:
        """Retorna um post já existente com o slug informado."""
        result = self._make_request(
            "GET",
            POSTS_ENDPOINT,
            params={
                "slug": slug,
                "context": "edit",
                "per_page": 1,
                "status": "publish,future,draft,pending,private",
            },
        )
        if isinstance(result, list) and result:
            return result[0]
        return None

    def update_post(
        self,
        post_id: int,
        title: Optional[str] = None,
        content: Optional[str] = None,
        status: Optional[str] = None,
        excerpt: Optional[str] = None,
        categories: Optional[List[int]] = None,
        tags: Optional[List[int]] = None,
        slug: Optional[str] = None,
        meta: Optional[Dict[str, Any]] = None,
    ) -> Dict:
        """
        Atualiza um post existente.

        Args:
            post_id: ID do post
            title: Novo título (opcional)
            content: Novo conteúdo (opcional)
            status: Novo status (opcional)

        Returns:
            Dados do post atualizado
        """
        payload = {}
        if title is not None:
            payload["title"] = title
        if content is not None:
            payload["content"] = content
        if status is not None:
            if status not in ALLOWED_POST_STATUSES:
                raise ValueError(f"Status de post inválido: {status}")
            payload["status"] = status
        if excerpt is not None:
            payload["excerpt"] = excerpt
        if categories is not None:
            payload["categories"] = categories
        if tags is not None:
            payload["tags"] = tags
        if slug is not None:
            payload["slug"] = slug
        if meta is not None:
            payload["meta"] = meta

        if not payload:
            raise ValueError("Informe ao menos um campo para atualizar")

        logger.info(f"Atualizando post ID: {post_id}")
        result = self._make_request("PUT", f"{POSTS_ENDPOINT}/{post_id}", data=payload)
        logger.info(f"✓ Post atualizado com sucesso")
        return result

    def delete_post(self, post_id: int, force: bool = False) -> Dict:
        """
        Deleta um post.

        Args:
            post_id: ID do post
            force: Se True, deleta permanentemente; se False, move para lixo

        Returns:
            Resposta da API
        """
        logger.info(f"Deletando post ID: {post_id} (force={force})")
        endpoint = f"{POSTS_ENDPOINT}/{post_id}"
        if force:
            endpoint += "?force=true"
        result = self._make_request("DELETE", endpoint)
        logger.info(f"✓ Post deletado com sucesso")
        return result
