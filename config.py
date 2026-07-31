"""
Configurações do Agente de Automação de Notícias para WordPress.
Carrega variáveis de ambiente do arquivo .env
"""

import os
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()

# Configurações do WordPress
WORDPRESS_URL = os.getenv("WORDPRESS_URL", "https://seusite.com.br").strip().rstrip("/")
WORDPRESS_USER = os.getenv("WORDPRESS_USER", "admin").strip()
WORDPRESS_APP_PASSWORD = os.getenv("PASS", "").strip()

# Configurações de API
API_TIMEOUT = int(os.getenv("API_TIMEOUT", "30"))
API_RETRY_COUNT = int(os.getenv("API_RETRY_COUNT", "3"))

# Configurações de mídia
MEDIA_FOLDER = os.getenv("MEDIA_FOLDER", "media")
MAX_IMAGE_SIZE = int(os.getenv("MAX_IMAGE_SIZE", "5242880"))  # 5MB em bytes

# Configurações de logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "logs/automation.log")
RSS_STATE_FILE = os.getenv("RSS_STATE_FILE", "state/rss_processed.json")

# Configurações padrão de posts
DEFAULT_POST_STATUS = os.getenv("DEFAULT_POST_STATUS", "draft")  # draft ou publish
DEFAULT_CATEGORY = int(os.getenv("DEFAULT_CATEGORY", "0"))  # 0 = Uncategorized

# Endpoints da API
WP_API_BASE = f"{WORDPRESS_URL}/wp-json/wp/v2"
POSTS_ENDPOINT = f"{WP_API_BASE}/posts"
MEDIA_ENDPOINT = f"{WP_API_BASE}/media"
CATEGORIES_ENDPOINT = f"{WP_API_BASE}/categories"
TAGS_ENDPOINT = f"{WP_API_BASE}/tags"
ALLOWED_POST_STATUSES = {"draft", "publish", "pending", "private", "future"}


def validate_config(require_credentials: bool = True) -> None:
    """Valida a configuração antes de acessar o WordPress."""
    if not WORDPRESS_URL.startswith(("http://", "https://")):
        raise ValueError("WORDPRESS_URL deve começar com http:// ou https://")
    if DEFAULT_POST_STATUS not in ALLOWED_POST_STATUSES:
        raise ValueError(f"DEFAULT_POST_STATUS inválido: {DEFAULT_POST_STATUS}")
    if API_TIMEOUT <= 0:
        raise ValueError("API_TIMEOUT deve ser maior que zero")
    if API_RETRY_COUNT < 0:
        raise ValueError("API_RETRY_COUNT não pode ser negativo")
    if require_credentials and (not WORDPRESS_USER or not WORDPRESS_APP_PASSWORD):
        raise ValueError("WORDPRESS_USER e PASS precisam estar configurados")
