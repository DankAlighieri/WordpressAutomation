"""
Índice de Navegação do Projeto
Guia completo de todos os arquivos e funcionalidades
"""

PROJECT_INDEX = """
═══════════════════════════════════════════════════════════════════════════════
🤖 AGENTE DE AUTOMAÇÃO DE NOTÍCIAS - ÍNDICE DO PROJETO
═══════════════════════════════════════════════════════════════════════════════

📁 ESTRUTURA DE ARQUIVOS
═══════════════════════════════════════════════════════════════════════════════

📄 DOCUMENTAÇÃO
├── README.md                 ← 📖 Documentação completa e detalhada
├── QUICKSTART.md            ← ⚡ Começar em 3 minutos
├── SETUP_GUIDE.py           ← 🔧 Guia de configuração do WordPress
└── PROJECT_INDEX.py         ← 📑 Este arquivo

🔐 CONFIGURAÇÃO
├── .env                     ← Suas credenciais (NÃO compartilhar!)
├── .env.example             ← Template para copiar
└── .gitignore              ← Ignora .env, logs, etc

🎯 CÓDIGO PRINCIPAL
├── automation_agent.py      ← 🤖 Agent principal (USE ISSO!)
├── wordpress_api.py         ← 🌐 API do WordPress
├── news_processor.py        ← 📰 Processador de conteúdo
├── config.py               ← ⚙️ Configurações
└── utils.py                ← 🔧 Utilitários e helpers

🧪 EXEMPLOS E INTEGRAÇÃO
├── main.py                 ← 📚 Exemplos interativos
├── rss_integration.py      ← 📡 Integração com feeds RSS
├── scheduler.py            ← 📅 Agendamento automático
└── posts_template.csv      ← 📊 Template para importar CSV

⚙️ DEPENDÊNCIAS
├── requirements.txt        ← Instale com: pip install -r requirements.txt
└── .gitignore             ← Protege informações sensíveis

📁 GERADOS AUTOMATICAMENTE
├── logs/                  ← Logs de execução
└── media/                 ← Imagens temporárias


═══════════════════════════════════════════════════════════════════════════════
🚀 COMO COMEÇAR
═══════════════════════════════════════════════════════════════════════════════

1. INSTALAÇÃO RÁPIDA (3 MINUTOS)
   → Leia: QUICKSTART.md
   
2. CONFIGURAÇÃO DETALHADA
   → Execute: python SETUP_GUIDE.py
   
3. PRIMEIROS PASSOS
   → Execute: python main.py
   
4. DOCUMENTAÇÃO COMPLETA
   → Leia: README.md


═══════════════════════════════════════════════════════════════════════════════
📚 EXEMPLOS DE USO
═══════════════════════════════════════════════════════════════════════════════

EXEMPLO 1: NOTÍCIA SIMPLES
──────────────────────────
    from automation_agent import NewsAutomationAgent
    agent = NewsAutomationAgent()
    post = agent.publish_simple_news(
        title="Minha Notícia",
        content="<p>Conteúdo</p>",
        status="publish"
    )

EXEMPLO 2: NOTÍCIA COM IMAGEM
──────────────────────────────
    post = agent.publish_news_with_image(
        title="Notícia com Foto",
        content="<p>Conteúdo</p>",
        image_path="imagem.jpg",
        status="publish"
    )

EXEMPLO 3: NOTÍCIA ESTRUTURADA
───────────────────────────────
    sections = [
        {'type': 'heading', 'content': 'Introdução', 'level': 2},
        {'type': 'text', 'content': 'Primeiro parágrafo'},
        {'type': 'image', 'image_id': 123},
    ]
    post = agent.publish_structured_news(
        title="Notícia",
        sections=sections
    )

EXEMPLO 4: PUBLICAR EM LOTE
──────────────────────────
    news_list = [
        {'title': 'Notícia 1', 'content': '<p>Conteúdo 1</p>'},
        {'title': 'Notícia 2', 'content': '<p>Conteúdo 2</p>'},
    ]
    results = agent.publish_batch_news(news_list)

EXEMPLO 5: INTEGRAÇÃO COM RSS
─────────────────────────────
    from rss_integration import RSSIntegration
    rss = RSSIntegration()
    posts = rss.publish_from_feed(
        feed_url="https://example.com/feed.xml",
        max_entries=5,
        status="publish"
    )

EXEMPLO 6: AGENDAMENTO AUTOMÁTICO
──────────────────────────────────
    from scheduler import NewsScheduler
    scheduler = NewsScheduler()
    scheduler.schedule_simple_post(
        time_str="09:00",
        title="Notícia do Dia",
        content="<p>Conteúdo</p>"
    )
    scheduler.run_continuous()

EXEMPLO 7: PROCESSAR CSV
─────────────────────────
    from utils import CSVProcessor
    from automation_agent import NewsAutomationAgent
    
    posts = CSVProcessor.parse_csv_to_posts("posts.csv")
    agent = NewsAutomationAgent()
    agent.publish_batch_news(posts)


═══════════════════════════════════════════════════════════════════════════════
🔧 UTILITÁRIOS DISPONÍVEIS
═══════════════════════════════════════════════════════════════════════════════

ContentCleaner
  • strip_html_tags()        - Remove tags HTML
  • extract_paragraphs()     - Extrai parágrafos
  • sanitize_html()          - Remove HTML perigoso
  • truncate_text()          - Limita tamanho

URLValidator
  • is_valid_url()           - Valida URL
  • normalize_url()          - Converte relativa em absoluta
  • extract_domain()         - Extrai domínio

TextFormatter
  • capitalize_title()       - Formata títulos
  • create_slug()            - Cria URL-friendly slug
  • highlight_keywords()     - Destaca palavras

ImageProcessor
  • get_image_info()         - Informações da imagem
  • is_valid_image_format()  - Valida formato
  • get_image_dimensions()   - Dimensões (requer Pillow)

CSVProcessor
  • parse_csv_to_posts()     - Converte CSV em posts
  • create_csv_template()    - Cria template CSV


═══════════════════════════════════════════════════════════════════════════════
📋 CHECKLIST DE CONFIGURAÇÃO
═══════════════════════════════════════════════════════════════════════════════

Configuração Inicial:
  ☐ Instalar dependências: pip install -r requirements.txt
  ☐ Copiar .env.example para .env
  ☐ Preencher WORDPRESS_URL em .env
  ☐ Preencher WORDPRESS_USER em .env
  ☐ Gerar Application Password no WordPress
  ☐ Preencher PASS em .env

Validação:
  ☐ Executar: python -c "from automation_agent import NewsAutomationAgent; \
                         agent = NewsAutomationAgent(); agent.test_connection()"
  ☐ Deve mostrar: "✅ Conexão bem-sucedida!"

Primeiro Post:
  ☐ Executar: python main.py
  ☐ Escolher opção 1
  ☐ Verificar se post foi criado no WordPress


═══════════════════════════════════════════════════════════════════════════════
🎯 CASOS DE USO COMUNS
═══════════════════════════════════════════════════════════════════════════════

USE CASE 1: Sincronizar Blog Externo
─────────────────────────────────────
Copiar notícias de outro blog para seu WordPress.

   1. Integre com RSS: rss_integration.py
   2. Agende sincronização: scheduler.py
   3. Configure: schedule_rss_feed()

USE CASE 2: Publicação Manual com Interface
─────────────────────────────────────────────
Criar interface simples para publicar.

   1. Use: main.py (exemplos interativos)
   2. Adapte para suas necessidades
   3. Crie web interface com Flask/Django

USE CASE 3: Automação Completa
───────────────────────────────
Publicar notícias automaticamente em horários fixos.

   1. Configure feeds RSS
   2. Use: scheduler.py
   3. Execute em servidor contínuo

USE CASE 4: Importar Planilha (CSV)
────────────────────────────────────
Publicar múltiplas notícias de um CSV.

   1. Prepare CSV com: CSVProcessor.create_csv_template()
   2. Preencha dados
   3. Use: agent.publish_batch_news()

USE CASE 5: Processamento de Conteúdo
──────────────────────────────────────
Converter conteúdo externo para Gutenberg.

   1. Limpe com: ContentCleaner
   2. Formate com: GutenbergFormatter
   3. Publique com: agent


═══════════════════════════════════════════════════════════════════════════════
🔒 SEGURANÇA
═══════════════════════════════════════════════════════════════════════════════

✅ Boas Práticas
   • Nunca compartilhe .env
   • Use Application Passwords (não senhas regulares)
   • Revogue credenciais não usadas
   • Mantenha logs em servidor seguro
   • Use HTTPS sempre

❌ Não Faça
   • Hardcode credenciais no código
   • Compartilhe senhas por email
   • Publique .env no GitHub
   • Use conta admin para automação


═══════════════════════════════════════════════════════════════════════════════
📞 TROUBLESHOOTING RÁPIDO
═══════════════════════════════════════════════════════════════════════════════

"401 Unauthorized"
   → Verifique WORDPRESS_USER e PASS no .env
   → Regenere Application Password no WordPress

"403 Forbidden"
   → Usuário precisa de role "Editor" ou "Administrator"
   → Verifique em: Usuários > [Seu Usuário]

"Connection refused"
   → Verifique WORDPRESS_URL (sem barra final)
   → Teste: curl https://seusite.com/wp-json/

"ModuleNotFoundError: No module named 'requests'"
   → Execute: pip install -r requirements.txt

Logs de Erro
   → Verifique: logs/automation.log


═══════════════════════════════════════════════════════════════════════════════
📚 REFERÊNCIAS ÚTEIS
═══════════════════════════════════════════════════════════════════════════════

Documentação:
   • WP-REST API: https://developer.wordpress.org/rest-api/
   • Gutenberg: https://github.com/WordPress/gutenberg
   • Python requests: https://requests.readthedocs.io/

Ferramentas:
   • Postman: https://www.postman.com/ (testar API)
   • cURL: https://curl.se/ (linha de comando)
   • VSCode REST Client: https://marketplace.visualstudio.com/

Comunidades:
   • WordPress Forums: https://wordpress.org/support/
   • Stack Overflow: https://stackoverflow.com/questions/tagged/wordpress-rest-api
   • GitHub Issues: https://github.com/WordPress/WordPress/issues


═══════════════════════════════════════════════════════════════════════════════
💡 PRÓXIMOS PASSOS
═══════════════════════════════════════════════════════════════════════════════

Passo 1: Leia QUICKSTART.md
   → Configuração rápida em 3 minutos

Passo 2: Execute main.py
   → Explore exemplos interativos

Passo 3: Leia README.md
   → Documentação completa e detalhada

Passo 4: Customize para seu uso
   → Adapte exemplos para sua necessidade

Passo 5: Automatize
   → Configure scheduler.py para rodar continuamente

═══════════════════════════════════════════════════════════════════════════════
✨ DESENVOLVIDO COM AMOR PARA AUTOMATIZAR NOTÍCIAS ✨
═══════════════════════════════════════════════════════════════════════════════
"""

if __name__ == "__main__":
    print(PROJECT_INDEX)
