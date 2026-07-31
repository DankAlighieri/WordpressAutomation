"""
START HERE - Comece Aqui! 🚀
Guia visual para começar com o agente
"""

START_GUIDE = """
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║                     🤖 BEM-VINDO AO AGENTE!                               ║
║                                                                            ║
║    Você acaba de receber um agente profissional de automação de            ║
║    notícias para WordPress com Gutenberg! 🎉                              ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝


⚡ COMECE AQUI - 3 PASSOS (5 MINUTOS)
═══════════════════════════════════════════════════════════════════════════════

┌─ PASSO 1: INSTALAR ─────────────────────────────────────────────────────┐
│                                                                          │
│  Execute no terminal:                                                   │
│  $ pip install -r requirements.txt                                      │
│                                                                          │
│  Isso instala as 5 dependências necessárias                             │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘

┌─ PASSO 2: CONFIGURAR ───────────────────────────────────────────────────┐
│                                                                          │
│  1. Abra o arquivo ".env" com um editor de texto                        │
│  2. Preencha com suas informações do WordPress:                         │
│                                                                          │
│     WORDPRESS_URL=https://seusite.com.br                                │
│     WORDPRESS_USER=seu_usuario_wordpress                                │
│     PASS=sua_senha_de_aplicativo_copiada_do_wordpress                   │
│                                                                          │
│  ℹ️  Como gerar a senha:                                               │
│     Vá em WordPress > Usuários > Seu Perfil                             │
│     Role até "Senhas de Aplicativo"                                     │
│     Digite "Agente de Automação" e gere                                 │
│     Copie a senha (tipo: ●●●● ●●●● ●●●● ●●●●)                         │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘

┌─ PASSO 3: TESTAR ───────────────────────────────────────────────────────┐
│                                                                          │
│  Execute:                                                               │
│  $ python test_quick.py                                                 │
│                                                                          │
│  Deve mostrar: ✅ CONEXÃO ESTABELECIDA COM SUCESSO!                    │
│                                                                          │
│  Se der erro 401, verifique credenciais no .env                         │
│  Se der erro de importação, execute o passo 1 novamente                 │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘

✅ Pronto! Você está configurado!


🎯 FORMAS DE USAR
═══════════════════════════════════════════════════════════════════════════════

┌─ OPÇÃO 1️⃣  MENU INTERATIVO (Iniciantes) ────────────────────────────────┐
│                                                                          │
│  $ python main.py                                                       │
│                                                                          │
│  Menu interativo com exemplos de:                                       │
│  • Publicar notícia simples                                             │
│  • Publicar com imagem                                                  │
│  • Publicar estruturada                                                 │
│  • Publicar em lote                                                     │
│  • Listar categorias e tags                                             │
│                                                                          │
│  👉 RECOMENDADO PARA COMEÇAR!                                           │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘

┌─ OPÇÃO 2️⃣  CLI COMPLETO (Intermediários) ──────────────────────────────┐
│                                                                          │
│  $ python cli.py                                                        │
│                                                                          │
│  Interface de linha de comando com:                                     │
│  • Publicar diferentes tipos de notícia                                 │
│  • Integração RSS                                                       │
│  • Agendamento                                                          │
│  • Gerenciamento de posts                                               │
│  • Utilitários                                                          │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘

┌─ OPÇÃO 3️⃣  CÓDIGO PYTHON (Avançados) ────────────────────────────────┐
│                                                                          │
│  from automation_agent import NewsAutomationAgent                       │
│                                                                          │
│  agent = NewsAutomationAgent()                                          │
│  post = agent.publish_simple_news(                                      │
│      title="Minha Notícia",                                             │
│      content="<p>Conteúdo aqui</p>",                                    │
│      status="publish"                                                   │
│  )                                                                       │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘

┌─ OPÇÃO 4️⃣  AUTOMAÇÃO COM SCHEDULER (Avançado) ──────────────────────────┐
│                                                                          │
│  from scheduler import NewsScheduler                                    │
│                                                                          │
│  scheduler = NewsScheduler()                                            │
│  scheduler.schedule_simple_post(                                        │
│      "09:00",                                                           │
│      "Notícia Diária",                                                  │
│      "<p>Conteúdo automático</p>"                                       │
│  )                                                                       │
│  scheduler.run_continuous()  # Roda 24/7                                │
│                                                                          │
└──────────────────────────────────────────────────────────────────────────┘


📚 DOCUMENTAÇÃO POR NIVEL
═══════════════════════════════════════════════════════════════════════════════

👶 INICIANTE
   Leia em ordem:
   1. ⚡ QUICKSTART.md (3 minutos)
   2. 🚀 Execute: python main.py
   3. 📖 README.md (seção "Guia de Uso")

👨‍💻 INTERMEDIÁRIO
   Explore:
   1. 📋 PROJECT_INDEX.py (visão geral)
   2. 💻 Execute: python cli.py
   3. 📖 README.md completo
   4. 📡 rss_integration.py (integração RSS)

🔧 AVANÇADO
   Desenvolva:
   1. 📘 README.md (arquitetura)
   2. 📊 Customizar automation_agent.py
   3. ⚙️ Criar sua integração customizada
   4. 📅 Configurar scheduler.py


🔥 EXEMPLOS RÁPIDOS
═══════════════════════════════════════════════════════════════════════════════

EXEMPLO 1: Publicar Notícia Simples
───────────────────────────────────
   from automation_agent import NewsAutomationAgent
   
   agent = NewsAutomationAgent()
   post = agent.publish_simple_news(
       title="Breaking News!",
       content="<p>Algo importante aconteceu</p>",
       status="draft"  # use "publish" para publicar ao vivo
   )
   print(f"Post criado: {post['id']}")

EXEMPLO 2: Com Imagem em Destaque
──────────────────────────────────
   post = agent.publish_news_with_image(
       title="Foto do dia",
       content="<p>Que foto incrível!</p>",
       image_path="caminho/para/imagem.jpg",
       status="publish"
   )

EXEMPLO 3: Publicar de um Feed RSS
──────────────────────────────────
   from rss_integration import RSSIntegration
   
   rss = RSSIntegration()
   posts = rss.publish_from_feed(
       feed_url="https://g1.globo.com/feed",
       max_entries=5,
       status="publish"
   )
   print(f"{len(posts)} posts importados!")

EXEMPLO 4: Agendar Publicação Diária
────────────────────────────────────
   from scheduler import NewsScheduler
   
   scheduler = NewsScheduler()
   scheduler.schedule_simple_post(
       "09:00",  # horário
       "Notícia Matinal",
       "<p>Bom dia, leitor!</p>"
   )
   scheduler.run_continuous()  # Roda forever


📁 ARQUIVOS PRINCIPAIS
═══════════════════════════════════════════════════════════════════════════════

CÓDIGO:
   automation_agent.py    ← 🎯 CLASSE PRINCIPAL - USE ISSO!
   wordpress_api.py       ← Comunicação com WordPress
   news_processor.py      ← Formatação para Gutenberg
   config.py             ← Configurações
   utils.py              ← Funções auxiliares

FERRAMENTAS:
   main.py               ← Menu com exemplos
   cli.py                ← Interface de comando
   rss_integration.py    ← Integração RSS
   scheduler.py          ← Agendamento automático

DOCUMENTAÇÃO:
   README.md             ← Guia completo (LEIA ISSO)
   QUICKSTART.md         ← Comece em 3 minutos
   SETUP_GUIDE.py        ← Configuração do WordPress
   PROJECT_INDEX.py      ← Índice do projeto
   SUMMARY.md            ← Resumo de tudo

CONFIGURAÇÃO:
   .env                  ← SUAS CREDENCIAIS (secreto!)
   .env.example         ← Template
   requirements.txt     ← Dependências


🚨 PROBLEMAS COMUNS
═══════════════════════════════════════════════════════════════════════════════

❌ "401 Unauthorized"
   → Verifique PASS no .env (copie corretamente a senha)
   → Regenere a Application Password no WordPress

❌ "ModuleNotFoundError: No module named 'requests'"
   → Execute: pip install -r requirements.txt

❌ "Connection refused"
   → Verifique WORDPRESS_URL (sem barra final)
   → Teste no navegador: https://seusite.com/wp-json/

❌ "Arquivo não encontrado"
   → Certifique-se de estar na pasta correta
   → Execute: python -c "import os; print(os.getcwd())"

Para resolver qualquer coisa:
   1. Leia o arquivo logs/automation.log
   2. Execute: python test_quick.py
   3. Consulte: SETUP_GUIDE.py


✨ FEATURES PRINCIPAIS
═══════════════════════════════════════════════════════════════════════════════

✅ Publicação simples de notícias
✅ Suporte a imagens com upload automático
✅ Publicação em lote (CSV ou lista)
✅ Integração com feeds RSS
✅ Agendamento automático 24/7
✅ Suporte completo a Gutenberg
✅ Múltiplas categorias e tags
✅ Tratamento robusto de erros
✅ Logging detalhado
✅ Altamente customizável


🎓 FLUXO DE APRENDIZADO SUGERIDO
═══════════════════════════════════════════════════════════════════════════════

DIA 1 - COMEÇAR:
   ☐ Ler QUICKSTART.md
   ☐ Configurar .env
   ☐ Executar test_quick.py
   ☐ Rodar main.py uma vez

DIA 2 - EXPLORAR:
   ☐ Ler PROJECT_INDEX.py
   ☐ Experimentar main.py (todos exemplos)
   ☐ Tentar primeira publicação via código

DIA 3 - PRATICAR:
   ☐ Ler README.md completo
   ☐ Explorar rss_integration.py
   ☐ Criar primeira automação RSS

DIA 4 - DOMINAR:
   ☐ Estudar automation_agent.py
   ☐ Configurar scheduler.py
   ☐ Criar automação própria

DIA 5+- CUSTOMIZAR:
   ☐ Estender NewsProcessor
   ☐ Integrar suas fontes
   ☐ Criar utilitários próprios


🚀 PRÓXIMO PASSO
═══════════════════════════════════════════════════════════════════════════════

AGORA ESCOLHA:

┌─────────────────────────────────────────────────────────────────────────┐
│ OPÇÃO A: Verificar Instalação                                           │
│                                                                          │
│ $ python test_quick.py                                                  │
│                                                                          │
│ Valida que tudo está configurado corretamente                           │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│ OPÇÃO B: Explorar Menu Interativo                                       │
│                                                                          │
│ $ python main.py                                                        │
│                                                                          │
│ Exemplos guiados para aprender na prática                               │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│ OPÇÃO C: Ler Documentação                                               │
│                                                                          │
│ 1. Abra QUICKSTART.md (3 minutos)                                      │
│ 2. Depois leia README.md (completo)                                    │
│                                                                          │
│ Entenda a teoria antes de usar                                          │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│ OPÇÃO D: Começar a Usar                                                 │
│                                                                          │
│ Abra um editor Python e escreva:                                        │
│                                                                          │
│ from automation_agent import NewsAutomationAgent                        │
│ agent = NewsAutomationAgent()                                           │
│ agent.publish_simple_news(                                              │
│     title="Teste",                                                      │
│     content="<p>Funciona!</p>",                                         │
│     status="draft"                                                      │
│ )                                                                        │
│                                                                          │
│ Aprender fazendo!                                                       │
└─────────────────────────────────────────────────────────────────────────┘


═══════════════════════════════════════════════════════════════════════════════
                     Escolha uma opção e bom trabalho! 🚀
═══════════════════════════════════════════════════════════════════════════════
"""

if __name__ == "__main__":
    print(START_GUIDE)
    input("\nPressione Enter para sair...")
