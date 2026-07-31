"""
Teste rápido do agente
Execute para validar a instalação
"""

import sys
import logging

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

print("""
╔════════════════════════════════════════════════════════════════════════════╗
║     🤖 AGENTE DE AUTOMAÇÃO DE NOTÍCIAS - TESTE RÁPIDO                      ║
╚════════════════════════════════════════════════════════════════════════════╝
""")

try:
    print("✓ Verificando dependências...")
    import requests
    import dotenv
    import feedparser
    import schedule
    print("  └─ Todas as dependências instaladas!")

    print("\n✓ Importando módulos...")
    from config import WORDPRESS_URL, WORDPRESS_USER
    from automation_agent import NewsAutomationAgent
    from news_processor import GutenbergFormatter
    from rss_integration import RSSIntegration
    from scheduler import NewsScheduler
    from utils import ContentCleaner, TextFormatter
    print("  └─ Todos os módulos carregados!")

    print("\n✓ Criando agente...")
    agent = NewsAutomationAgent()
    print("  └─ Agente criado com sucesso!")

    print("\n✓ Testando conexão com WordPress...")
    print(f"  → URL: {WORDPRESS_URL}")
    print(f"  → Usuário: {WORDPRESS_USER}")

    if agent.test_connection():
        print("  └─ ✅ CONEXÃO ESTABELECIDA COM SUCESSO!")

        print("\n" + "="*76)
        print("🎉 TUDO PRONTO! Seu agente está funcional!")
        print("="*76)

        print("""
PRÓXIMAS ETAPAS:

1. Execute exemplos interativos:
   python main.py

2. Leia documentação rápida:
   python QUICKSTART.md  (ou abra em editor)

3. Explore guia completo:
   python README.md  (ou abra em editor)

4. Entenda a estrutura:
   python PROJECT_INDEX.py

5. Configure automação avançada:
   python scheduler.py

EXEMPLOS RÁPIDOS:

   # Publicar notícia simples
   from automation_agent import NewsAutomationAgent
   agent = NewsAutomationAgent()
   agent.publish_simple_news(
       title="Teste",
       content="<p>Notícia</p>",
       status="draft"
   )

   # Integrar com RSS
   from rss_integration import RSSIntegration
   rss = RSSIntegration()
   rss.publish_from_feed("https://example.com/feed.xml")

   # Agendar automação
   from scheduler import NewsScheduler
   scheduler = NewsScheduler()
   scheduler.schedule_simple_post("09:00", "Diária", "<p>Conteúdo</p>")
""")

    else:
        print("  └─ ⚠️  Não foi possível conectar ao WordPress")
        print("\nVERIFIQUE:")
        print("  1. Arquivo .env está configurado corretamente")
        print("  2. WORDPRESS_URL é válido")
        print("  3. WORDPRESS_USER existe no WordPress")
        print("  4. PASS (senha de aplicativo) foi copiada corretamente")
        print("\nExecute para guia completo:")
        print("  python SETUP_GUIDE.py")

except ImportError as e:
    print(f"\n❌ ERRO: Dependência ausente")
    print(f"   {str(e)}")
    print("\nInstale com:")
    print("  pip install -r requirements.txt")
    sys.exit(1)

except Exception as e:
    print(f"\n❌ ERRO: {str(e)}")
    print("\nVerifique:")
    print("  1. Arquivo .env existe e está configurado")
    print("  2. Todas as dependências foram instaladas")
    print("  3. Sintaxe dos arquivos Python")
    sys.exit(1)

print("\n" + "="*76)
print("📞 Dúvidas? Leia os arquivos de documentação")
print("="*76 + "\n")
