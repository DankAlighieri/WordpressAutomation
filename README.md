# 🤖 Agente de Automação de Notícias para WordPress

Um agente Python robusto e profissional para automatizar a publicação de notícias em blogs WordPress que utilizam o editor Gutenberg.

## 📋 Características

- ✅ **Publicação automática de notícias** com formatação Gutenberg
- 📸 **Upload automático de imagens** com suporte a imagem em destaque
- 📦 **Publicação em lote** de múltiplas notícias
- 🏷️ **Suporte a categorias e tags**
- 📝 **Conteúdo estruturado** com múltiplas seções
- 🎨 **Blocos Gutenberg** nativos (parágrafos, títulos, listas, citações, código)
- 🔐 **Autenticação segura** com Application Passwords
- ⚠️ **Tratamento robusto de erros** com retry apenas em operações idempotentes
- 🔁 **Proteção contra duplicatas** por chave determinística em JSON e RSS
- 📊 **Logging detalhado** de todas as operações
- 🧪 **Testes de conexão** automáticos

## 🚀 Instalação Rápida

### 1. Pré-requisitos

- Python 3.8+
- pip (gerenciador de pacotes Python)
- Acesso ao painel WordPress com permissões de administrador

### 2. Clonar/Preparar o Projeto

```bash
cd c:\Users\lauky\postAutomation
```

### 3. Instalar Dependências

```bash
pip install -r requirements.txt
```

O suporte opcional para consultar dimensões locais de imagens pode ser instalado
separadamente com `pip install -r requirements-images.txt`. Ele não é necessário
para enviar imagens ao WordPress.

### 4. Configurar Credenciais do WordPress

#### A. Gerar Senha de Aplicativo no WordPress

1. Acesse o painel WordPress
2. Vá para **Usuários > Seu Perfil**
3. Role até **Senhas de Aplicativo**
4. Digite um nome (ex: "Automation Agent")
5. Clique em **Gerar Senha**
6. Copie a senha gerada

#### B. Configurar o arquivo `.env`

1. Abra o arquivo `.env` na raiz do projeto (ou copie `.env.example` para `.env`)
2. Preencha com suas informações:

```env
WORDPRESS_URL=https://seusite.com.br
WORDPRESS_USER=seu_usuario_wordpress
PASS=sua_senha_de_aplicativo_aqui
DEFAULT_POST_STATUS=draft
```

**Importante:** Nunca compartilhe seu arquivo `.env` ou publique-o em repositórios públicos!

## 📖 Guia de Uso

### Uso Básico - Notícia Simples

```python
from automation_agent import NewsAutomationAgent

# Inicializar o agente
agent = NewsAutomationAgent()

# Testar conexão
agent.test_connection()

# Publicar uma notícia simples
post = agent.publish_simple_news(
    title="Minha Primeira Notícia",
    content="<p>Conteúdo da notícia aqui</p>",
    excerpt="Um breve resumo",
    status="draft"
)

print(f"Notícia publicada! ID: {post['id']}")
print(f"Link: {post['link']}")
```

### Importar JSON com segurança

O comando mostra uma prévia e não altera o WordPress por padrão:

```bash
python postar_de_json.py post.json
```

Para criar os posts, ainda em rascunho quando o JSON pedir publicação:

```bash
python postar_de_json.py post.json --execute
```

Use `--allow-publish` junto com `--execute` somente depois de revisar a prévia.
Importações repetidas do mesmo conteúdo reutilizam a mesma chave de deduplicação.

Para reaplicar melhorias de formatação em um rascunho já importado, sem criar
outro post:

```bash
python postar_de_json.py post.json --execute --update-existing
```

O JSON também aceita configuração do Yoast SEO quando esses metadados estão
registrados para escrita na REST API do WordPress:

```json
{
  "slug": "irpf-2026-prazos-regras-documentos",
  "seo": {
    "focus_keyphrase": "IRPF 2026",
    "title": "IRPF 2026: prazos, regras e documentos | Zênite",
    "meta_description": "Descrição otimizada para os resultados de pesquisa."
  }
}
```

A prévia do importador mostra esses campos e um indicador local aproximado de
palavras de transição e tamanho médio das frases.

### Notícia com Imagem em Destaque

```python
# Publicar com imagem
post = agent.publish_news_with_image(
    title="Notícia com Foto",
    content="<p>Conteúdo com imagem em destaque</p>",
    image_path="caminho/para/imagem.jpg",
    image_alt="Descrição da imagem",
    status="publish"
)
```

### Notícia Estruturada com Múltiplas Seções

```python
sections = [
    {
        "type": "heading",
        "content": "Introdução",
        "level": 2
    },
    {
        "type": "text",
        "content": "Primeiro parágrafo da notícia"
    },
    {
        "type": "heading",
        "content": "Detalhes",
        "level": 3
    },
    {
        "type": "list",
        "items": ["Ponto 1", "Ponto 2", "Ponto 3"],
        "ordered": False
    },
    {
        "type": "quote",
        "content": "Uma citação importante",
        "author": "Autor da Citação"
    }
]

post = agent.publish_structured_news(
    title="Notícia Estruturada",
    sections=sections,
    status="publish"
)
```

### Publicar Lote de Notícias

```python
news_list = [
    {
        "title": "Notícia 1",
        "content": "<p>Conteúdo 1</p>",
        "excerpt": "Resumo 1"
    },
    {
        "title": "Notícia 2",
        "content": "<p>Conteúdo 2</p>",
        "excerpt": "Resumo 2"
    }
]

results = agent.publish_batch_news(news_list)
print(f"{len(results)} notícias publicadas!")
```

### Tipos de Seção Disponíveis

```python
sections = [
    # Parágrafo
    {"type": "text", "content": "Texto do parágrafo"},
    
    # Cabeçalho
    {"type": "heading", "content": "Título", "level": 2},
    
    # Imagem (requer upload prévio)
    {"type": "image", "image_id": 123, "alt": "Descrição", "caption": "Legenda"},
    
    # Lista não ordenada
    {"type": "list", "items": ["Item 1", "Item 2"], "ordered": False},
    
    # Lista ordenada
    {"type": "list", "items": ["Primeiro", "Segundo"], "ordered": True},
    
    # Citação
    {"type": "quote", "content": "Texto da citação", "author": "Autor"},
    
    # Código
    {"type": "code", "content": "print('Hello')", "language": "python"}
]
```

### Exemplos de Execução

Teste o agente com exemplos interativos:

```bash
python main.py
```

Execute os testes automatizados sem publicar conteúdo:

```bash
python -m unittest discover -s tests -v
```

Você será apresentado com um menu para escolher exemplos como:
- Publicar notícia simples
- Publicar notícia estruturada
- Publicar em lote
- Listar categorias e tags
- Publicar com conteúdo avançado

## 🏗️ Arquitetura do Projeto

```
postAutomation/
├── config.py              # Configurações centralizadas
├── wordpress_api.py       # Classe para interagir com WP-REST API
├── news_processor.py      # Processador de conteúdo e Gutenberg
├── automation_agent.py    # Agente principal de automação
├── main.py               # Exemplos e menu interativo
├── requirements.txt      # Dependências Python
├── .env                  # Credenciais (não versionado)
├── .env.example         # Template de .env
└── README.md            # Esta documentação
```

### Módulos Principais

#### `config.py`
Centraliza todas as configurações do projeto. Carrega variáveis do arquivo `.env`.

#### `wordpress_api.py`
Classe `WordPressAPI` com métodos para:
- Criar, atualizar e deletar posts
- Upload de mídia
- Obter categorias e tags
- Tratamento de erros com retry automático somente para GET, PUT e DELETE

#### `news_processor.py`
Classes para processar conteúdo:
- `GutenbergFormatter`: Cria blocos Gutenberg HTML
- `NewsProcessor`: Processa artigos de notícia completos

#### `automation_agent.py`
Classe `NewsAutomationAgent` que orquestra o workflow:
- Publicação de notícias simples e estruturadas
- Upload de imagens
- Publicação em lote
- Listagem de categorias/tags
- Testes de conexão

## 🔒 Segurança

### Boas Práticas

1. **Nunca compartilhe o arquivo `.env`**
   - Está configurado em `.gitignore`
   - Contém credenciais sensíveis

2. **Use Application Passwords**
   - Mais seguro que senhas regulares
   - Pode ser revogado facilmente
   - Não exponha em código front-end

3. **Variáveis de Ambiente**
   - Todas as credenciais carregam de `.env`
   - Nunca hardcode credenciais no código

4. **Logs Protegidos**
   - Logs são salvos em `logs/`
   - Adicione `logs/` ao `.gitignore` se contiver dados sensíveis

## 📝 Exemplos Práticos

### Integração com Fonte RSS

```python
import feedparser
from automation_agent import NewsAutomationAgent

agent = NewsAutomationAgent()

# Parsear um feed RSS
feed = feedparser.parse('https://example.com/feed.xml')

# Publicar últimas notícias
for entry in feed.entries[:5]:
    agent.publish_simple_news(
        title=entry.title,
        content=entry.summary,
        excerpt=entry.title[:100],
        status="publish"
    )
```

### Scheduler Automático

```python
import schedule
import time
from automation_agent import NewsAutomationAgent

agent = NewsAutomationAgent()

def publish_daily_news():
    agent.publish_simple_news(
        title="Notícia do Dia",
        content="<p>Conteúdo atualizado automaticamente</p>",
        status="publish"
    )

# Agendar para rodar diariamente às 9h
schedule.every().day.at("09:00").do(publish_daily_news)

while True:
    schedule.run_pending()
    time.sleep(60)
```

### Envio com Categorias e Tags

```python
agent = NewsAutomationAgent()

# Listar categorias disponíveis
categories = agent.list_categories()  # Ex: [1, 2, 3]

# Listar tags
tags = agent.list_tags()  # Ex: [10, 11, 12]

# Publicar com categoria e tag
post = agent.publish_simple_news(
    title="Notícia Categorizada",
    content="<p>Conteúdo</p>",
    status="publish",
    categories=[2],  # ID da categoria
    tags=[10]       # ID da tag
)
```

## 🐛 Troubleshooting

### Erro de Autenticação (401)

```
❌ Autenticação falhou. Verifique credenciais.
```

**Solução:**
- Verifique se o `WORDPRESS_USER` está correto
- Verifique se a `PASS` (senha de aplicativo) está correta
- Regenere a senha de aplicativo no WordPress

### Erro de Permissão (403)

```
❌ Permissão negada. Usuário sem permissão.
```

**Solução:**
- Usuário precisa ter permissão de "Editor" ou "Administrador"
- No painel WordPress, vá em Usuários e verifique a role

### Erro de Conexão

```
❌ Erro na requisição: ...
```

**Solução:**
- Verifique se a `WORDPRESS_URL` está correta
- Teste manualmente: `https://seusite.com.br/wp-json/wp/v2/posts`
- Verifique firewall/proxy

### Imagem Muito Grande

```
ValueError: Arquivo muito grande (...). Máximo permitido: ...
```

**Solução:**
- Redimensione a imagem antes do upload
- Ou aumente `MAX_IMAGE_SIZE` em `.env`

## 📈 Performance e Escalabilidade

### Lote Grande de Notícias

Para publicar centenas de notícias:

```python
agent = NewsAutomationAgent()

# Processa em lotes de 10
for i in range(0, len(news_list), 10):
    batch = news_list[i:i+10]
    agent.publish_batch_news(batch)
    time.sleep(5)  # Aguarda entre lotes
```

### Scheduler com Retry

```python
import schedule
from automation_agent import NewsAutomationAgent

agent = NewsAutomationAgent()

def publish_with_retry():
    max_retries = 3
    for attempt in range(max_retries):
        try:
            agent.publish_simple_news(
                title="...",
                content="...",
                status="publish"
            )
            break
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)
            else:
                raise

schedule.every().day.at("09:00").do(publish_with_retry)
```

## 🤝 Contribuindo

Para melhorias ou correções:

1. Teste suas alterações
2. Mantenha a compatibilidade com versões antigas
3. Atualize a documentação
4. Siga o padrão de código existente

## 📄 Licença

Este projeto é fornecido como-é para fins educacionais e comerciais.

## 🆘 Suporte

Para dúvidas ou problemas:

1. Verifique a documentação acima
2. Consulte os logs em `logs/automation.log`
3. Teste a conexão com `agent.test_connection()`

## 🔄 Fluxo de Automação Sugerido

```
┌─────────────┐
│  Fonte de   │
│   Notícias  │ (RSS, API, BD, etc)
└──────┬──────┘
       │
       ▼
┌──────────────────┐
│  Processamento   │
│   do Conteúdo    │ (Formatação, imagens, etc)
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│   Upload de      │
│    Imagens       │ (Opcional)
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│   Publicação     │
│ via REST API     │
└──────┬───────────┘
       │
       ▼
┌──────────────────┐
│  Logs e Alerts   │
│  (Sucesso/Erro)  │
└──────────────────┘
```

---

**Desenvolvido com ❤️ para automatizar notícias no WordPress**
