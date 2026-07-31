#!/usr/bin/env python3
"""
CLI Principal - Agente de Automação de Notícias
Interface de linha de comando para todas as funcionalidades
"""

import os
import sys
import logging
from typing import List

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class CLI:
    """Interface de linha de comando para o agente."""

    def __init__(self):
        """Inicializa CLI."""
        self.agent = None
        self.rss = None
        self.scheduler = None

    def print_banner(self):
        """Exibe banner inicial."""
        print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║          🤖  AGENTE DE AUTOMAÇÃO DE NOTÍCIAS WORDPRESS                    ║
║                      Com Suporte a Gutenberg                              ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝
        """)

    def print_menu(self):
        """Exibe menu principal."""
        print("\n" + "="*76)
        print("📋 MENU PRINCIPAL")
        print("="*76)
        print("""
1. Publicar Notícias
   ├─ 1.1 Notícia simples
   ├─ 1.2 Notícia com imagem
   └─ 1.3 Notícia estruturada

2. Integração RSS
   ├─ 2.1 Sincronizar um feed
   └─ 2.2 Sincronizar múltiplos feeds

3. Agendamento
   ├─ 3.1 Agendar publicação diária
   ├─ 3.2 Agendar sincronização RSS
   └─ 3.3 Iniciar scheduler contínuo

4. Gerenciamento
   ├─ 4.1 Listar categorias
   ├─ 4.2 Listar tags
   ├─ 4.3 Atualizar post
   └─ 4.4 Mover post para a lixeira

5. Utilitários
   ├─ 5.1 Pré-visualizar CSV
   ├─ 5.2 Limpar HTML
   └─ 5.3 Criar slug

6. Documentação
   ├─ 6.1 Leia QUICKSTART
   ├─ 6.2 Leia README
   ├─ 6.3 Guia de Configuração
   └─ 6.4 Índice do Projeto

7. Sistema
   ├─ 7.1 Testar conexão
   ├─ 7.2 Ver configuração
   └─ 7.3 Sair
        """)

    def init_agent(self):
        """Inicializa agente."""
        if not self.agent:
            try:
                from automation_agent import NewsAutomationAgent

                self.agent = NewsAutomationAgent()
                logger.info("✓ Agente inicializado")
            except Exception as e:
                logger.error(f"❌ Erro ao inicializar agente: {e}")
                return False
        return True

    def handle_publish_news(self):
        """Menu de publicação de notícias."""
        if not self.init_agent():
            return

        print("\n" + "="*76)
        print("📰 PUBLICAR NOTÍCIAS")
        print("="*76)
        print("""
1. Notícia simples
2. Notícia com imagem
3. Notícia estruturada
4. Voltar
        """)

        choice = input("Opção: ").strip()

        if choice == "1":
            self.publish_simple()
        elif choice == "2":
            self.publish_with_image()
        elif choice == "3":
            self.publish_structured()

    def publish_simple(self):
        """Publicar notícia simples."""
        print("\n📝 NOTÍCIA SIMPLES")
        title = input("Título: ").strip()
        content = input("Conteúdo (HTML ou texto): ").strip()
        excerpt = input("Resumo (opcional): ").strip()
        status = input("Status [draft/publish]: ").strip() or "draft"

        try:
            post = self.agent.publish_simple_news(
                title=title,
                content=content,
                excerpt=excerpt,
                status=status,
            )
            print(f"\n✅ Notícia publicada!")
            print(f"ID: {post.get('id')}")
            print(f"Link: {post.get('link')}")
        except Exception as e:
            logger.error(f"❌ Erro: {e}")

    def publish_with_image(self):
        """Publicar notícia com imagem."""
        print("\n📸 NOTÍCIA COM IMAGEM")
        title = input("Título: ").strip()
        content = input("Conteúdo: ").strip()
        image_path = input("Caminho da imagem: ").strip()

        if not os.path.exists(image_path):
            print(f"❌ Arquivo não encontrado: {image_path}")
            return

        image_alt = input("Texto alternativo da imagem: ").strip()
        status = input("Status [draft/publish]: ").strip() or "draft"

        try:
            post = self.agent.publish_news_with_image(
                title=title,
                content=content,
                image_path=image_path,
                image_alt=image_alt,
                status=status,
            )
            print(f"\n✅ Notícia com imagem publicada!")
            print(f"ID: {post.get('id')}")
        except Exception as e:
            logger.error(f"❌ Erro: {e}")

    def publish_structured(self):
        """Publicar notícia estruturada."""
        print("\n📋 NOTÍCIA ESTRUTURADA")
        print("Criar seções (deixe título em branco para finalizar)")

        title = input("Título da notícia: ").strip()
        sections = []

        while True:
            print("\nAdicionar seção:")
            print("1. Parágrafo")
            print("2. Heading")
            print("3. Voltar")
            type_choice = input("Tipo: ").strip()

            if type_choice == "1":
                content = input("Texto: ").strip()
                sections.append({"type": "text", "content": content})
            elif type_choice == "2":
                content = input("Texto: ").strip()
                level = input("Nível [1-6]: ").strip()
                level = int(level) if level.isdigit() else 2
                sections.append(
                    {"type": "heading", "content": content, "level": level}
                )
            else:
                break

        if sections:
            try:
                post = self.agent.publish_structured_news(
                    title=title, sections=sections
                )
                print(f"\n✅ Notícia estruturada publicada!")
                print(f"ID: {post.get('id')}")
            except Exception as e:
                logger.error(f"❌ Erro: {e}")
        else:
            print("❌ Nenhuma seção adicionada")

    def handle_rss(self):
        """Menu de integração RSS."""
        from rss_integration import RSSIntegration

        print("\n" + "="*76)
        print("📡 INTEGRAÇÃO RSS")
        print("="*76)
        print("""
1. Sincronizar um feed
2. Sincronizar múltiplos feeds
3. Voltar
        """)

        choice = input("Opção: ").strip()

        if self.rss is None:
            self.rss = RSSIntegration()

        if choice == "1":
            feed_url = input("URL do feed RSS: ").strip()
            max_entries = input("Máximo de posts [5]: ").strip()
            max_entries = int(max_entries) if max_entries.isdigit() else 5

            try:
                posts = self.rss.publish_from_feed(
                    feed_url=feed_url,
                    max_entries=max_entries,
                    status="draft",
                )
                print(f"\n✅ {len(posts)} posts sincronizados!")
            except Exception as e:
                logger.error(f"❌ Erro: {e}")
        elif choice == "2":
            raw_urls = input("URLs dos feeds separadas por vírgula: ").strip()
            feed_urls = [url.strip() for url in raw_urls.split(",") if url.strip()]
            if not feed_urls:
                print("❌ Informe pelo menos uma URL")
                return
            results = self.rss.publish_multiple_feeds(feed_urls, status="draft")
            total = sum(
                1 for posts in results.values() for post in posts if "id" in post
            )
            print(f"\n✅ {total} post(s) criado(s) como rascunho")

    def handle_scheduler(self):
        """Configura e executa agendamentos locais."""
        if not self.init_agent():
            return
        from scheduler import NewsScheduler

        if self.scheduler is None:
            self.scheduler = NewsScheduler(agent=self.agent)

        print("\n1. Agendar post diário")
        print("2. Agendar RSS diário")
        print("3. Ver agenda")
        print("4. Iniciar scheduler")
        choice = input("Opção: ").strip()

        if choice == "1":
            time_str = input("Horário [HH:MM]: ").strip()
            title = input("Título: ").strip()
            content = input("Conteúdo: ").strip()
            status = input("Status [draft/publish]: ").strip() or "draft"
            self.scheduler.schedule_simple_post(
                time_str, title, content, status=status
            )
        elif choice == "2":
            time_str = input("Horário [HH:MM]: ").strip()
            feed_url = input("URL do feed: ").strip()
            status = input("Status [draft/publish]: ").strip() or "draft"
            self.scheduler.schedule_rss_feed(time_str, feed_url, status=status)
        elif choice == "3":
            self.scheduler.print_schedule()
        elif choice == "4":
            if not self.scheduler.get_scheduled_jobs():
                print("❌ Nenhuma tarefa agendada")
                return
            self.scheduler.run_continuous()

    def handle_management(self):
        """Gerencia posts, categorias e tags."""
        if not self.init_agent():
            return
        print("\n1. Listar categorias")
        print("2. Listar tags")
        print("3. Atualizar post")
        print("4. Mover post para a lixeira")
        choice = input("Opção: ").strip()
        if choice == "1":
            self.agent.list_categories()
        elif choice == "2":
            self.agent.list_tags()
        elif choice == "3":
            post_id = input("ID do post: ").strip()
            title = input("Novo título (opcional): ").strip() or None
            content = input("Novo conteúdo (opcional): ").strip() or None
            status = input("Novo status (opcional): ").strip() or None
            self.agent.update_news(int(post_id), title, content, status)
            print("✅ Post atualizado")
        elif choice == "4":
            post_id = input("ID do post: ").strip()
            confirmation = input("Digite LIXEIRA para confirmar: ").strip()
            if confirmation == "LIXEIRA":
                self.agent.wp_api.delete_post(int(post_id), force=False)
                print("✅ Post movido para a lixeira")

    def handle_utilities(self):
        """Executa utilitários que não alteram o WordPress."""
        from utils import ContentCleaner, TextFormatter, CSVProcessor

        print("\n1. Pré-visualizar CSV")
        print("2. Limpar HTML")
        print("3. Criar slug")
        choice = input("Opção: ").strip()
        if choice == "1":
            path = input("Arquivo CSV: ").strip()
            posts = CSVProcessor.parse_csv_to_posts(path)
            for index, post in enumerate(posts, 1):
                print(f"{index}. {post.get('title')} [{post.get('status')}]")
        elif choice == "2":
            print(ContentCleaner.sanitize_html(input("HTML: ")))
        elif choice == "3":
            print(TextFormatter.create_slug(input("Texto: ")))

    def handle_test(self):
        """Testar conexão."""
        if not self.init_agent():
            return

        print("\n" + "="*76)
        print("🧪 TESTE DE CONEXÃO")
        print("="*76)

        if self.agent.test_connection():
            print("\n✅ CONEXÃO BEM-SUCEDIDA!")
            print("\nVocê está pronto para usar o agente!")
        else:
            print("\n❌ FALHA NA CONEXÃO")
            print("\nVerifique:")
            print("  1. Arquivo .env está configurado")
            print("  2. Credenciais do WordPress estão corretas")
            print("  3. WordPress está acessível")

    def show_documentation(self, doc_type):
        """Exibe documentação."""
        files = {
            "1": ("QUICKSTART.md", "Guia Rápido"),
            "2": ("README.md", "Documentação Completa"),
            "3": ("SETUP_GUIDE.py", "Guia de Configuração"),
            "4": ("PROJECT_INDEX.py", "Índice do Projeto"),
        }

        if doc_type in files:
            file_name, title = files[doc_type]
            print(f"\n{'='*76}")
            print(f"📖 {title}")
            print("="*76)

            if os.path.exists(file_name):
                try:
                    with open(file_name, "r", encoding="utf-8") as f:
                        content = f.read()
                        # Para arquivos Python, executa como string
                        if file_name.endswith(".py"):
                            print(content.split('"""')[1])
                        else:
                            print(content[:2000])  # Primeiros 2000 caracteres
                    print("\n... (arquivo truncado)")
                    print(f"\nAbra {file_name} em seu editor para ver completo")
                except Exception as e:
                    logger.error(f"Erro ao ler arquivo: {e}")
            else:
                print(f"❌ Arquivo não encontrado: {file_name}")

    def run(self):
        """Executa CLI principal."""
        self.print_banner()

        while True:
            try:
                self.print_menu()
                choice = input("\nOpção: ").strip()

                if choice == "1":
                    self.handle_publish_news()
                elif choice == "2":
                    self.handle_rss()
                elif choice == "3":
                    self.handle_scheduler()
                elif choice == "4":
                    self.handle_management()
                elif choice == "5":
                    self.handle_utilities()
                elif choice in ["6.1", "6.2", "6.3", "6.4"]:
                    self.show_documentation(choice[2])
                elif choice == "6":
                    self.show_documentation("1")
                elif choice == "7.1":
                    self.handle_test()
                elif choice == "7.2":
                    print("\n⚙️  CONFIGURAÇÃO")
                    from config import WORDPRESS_URL, WORDPRESS_USER

                    print(f"URL: {WORDPRESS_URL}")
                    print(f"Usuário: {WORDPRESS_USER}")
                elif choice in ["7.3", "7", "q", "exit"]:
                    print("\n👋 Até logo!\n")
                    break
                else:
                    print("❌ Opção inválida!")

            except KeyboardInterrupt:
                print("\n\n⚠️  Interrompido pelo usuário")
                break
            except Exception as e:
                logger.error(f"❌ Erro: {e}")


def main():
    """Entrada principal."""
    cli = CLI()
    cli.run()


if __name__ == "__main__":
    main()
