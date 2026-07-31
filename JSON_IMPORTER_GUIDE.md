# 📥 Importador de JSON - Guia de Uso

## Visão Geral

O **Importador de JSON** permite publicar posts no WordPress diretamente de dados JSON. Aceita múltiplos formatos e fontes.

## SEO com Yoast

Quando os campos do Yoast estiverem registrados na REST API, inclua no post:

```json
{
  "slug": "meu-post-otimizado",
  "seo": {
    "focus_keyphrase": "frase-chave principal",
    "title": "Título SEO",
    "meta_description": "Metadescrição do resultado de pesquisa."
  }
}
```

Para atualizar um post já importado sem duplicá-lo, preserve a
`deduplication_key` e execute `python postar_de_json.py post.json --execute
--update-existing`.

---

## 🚀 Início Rápido

### Opção 1: Importar Post Único

```python
from json_importer import JSONPostImporter

importer = JSONPostImporter()

post = {
    "title": "Meu Primeiro Post",
    "content": "<p>Conteúdo do post</p>",
    "excerpt": "Resumo breve",
    "categories": [7, 1, 5],
    "status": "draft"
}

result = importer.import_single(post)
print(f"Post criado: ID {result['id']}")
```

### Opção 2: Importar JSON do Arquivo

```python
results = importer.import_from_file("posts.json")
importer.print_summary(results)
```

### Opção 3: Importar de String JSON

```python
json_str = '''[
    {"title": "Post 1", "content": "<p>Conteúdo 1</p>"},
    {"title": "Post 2", "content": "<p>Conteúdo 2</p>"}
]'''

results = importer.import_from_string(json_str)
```

### Opção 4: Importar de Dicionário

```python
data = {"title": "Post", "content": "<p>Conteúdo</p>"}
result = importer.import_from_dict(data)
```

---

## 📋 Formatos Aceitos

### Formato Simples (Recomendado)

```json
{
    "title": "Título do Post",
    "content": "<p>Conteúdo HTML</p>",
    "excerpt": "Resumo opcional",
    "categories": [1, 2, 3],
    "tags": [10, 11],
    "status": "draft"
}
```

### Formato WordPress (Exportado)

```json
{
    "title": {
        "rendered": "Título do Post"
    },
    "content": {
        "rendered": "<p>Conteúdo</p>"
    },
    "excerpt": {
        "rendered": "Resumo"
    },
    "categories": [1, 2],
    "status": "publish"
}
```

### Formatos Mistos

O importador é flexível e aceita mistura:

```json
{
    "title": "Título Direto",
    "content": {
        "rendered": "<p>Conteúdo Renderizado</p>"
    },
    "excerpt": "Resumo Direto",
    "categories": [1, 2]
}
```

---

## 🔧 Campos Suportados

| Campo | Tipo | Obrigatório | Descrição |
|-------|------|-------------|-----------|
| `title` | string | ✅ | Título do post |
| `content` | string | ❌ | Conteúdo HTML |
| `excerpt` | string | ❌ | Resumo/descrição |
| `status` | string | ❌ | "draft" ou "publish" |
| `categories` | array | ❌ | IDs das categorias |
| `tags` | array | ❌ | IDs das tags |
| `date` | string | ❌ | Data (ISO 8601) |

---

## 💾 Estrutura de Arquivo JSON

### Um Post

```json
{
    "title": "Meu Post",
    "content": "<p>Conteúdo</p>",
    "categories": [1, 2]
}
```

### Múltiplos Posts

```json
[
    {
        "title": "Post 1",
        "content": "<p>Conteúdo 1</p>"
    },
    {
        "title": "Post 2",
        "content": "<p>Conteúdo 2</p>"
    }
]
```

---

## 📖 Exemplos Práticos

### Exemplo 1: Importar JSON Simples

```python
from json_importer import JSONPostImporter

importer = JSONPostImporter()

posts = [
    {
        "title": "IRPF 2026",
        "content": "<p>Guia completo...</p>",
        "excerpt": "Tudo que você precisa saber",
        "categories": [7, 1, 5]  # IDs do WordPress
    }
]

results = importer.import_batch(posts)

for result in results:
    if "id" in result:
        print(f"✅ Post {result['id']} criado")
    else:
        print(f"❌ Erro: {result['error']}")
```

### Exemplo 2: Exportar e Re-importar

```python
import json

# Exportar posts do WordPress
with open("backup_posts.json", "r") as f:
    exported_posts = json.load(f)

# Re-importar em outro site
importer = JSONPostImporter()
results = importer.import_from_file("backup_posts.json")
```

### Exemplo 3: Converter CSV para JSON

```python
import csv
import json

# Ler CSV
posts = []
with open("posts.csv", "r", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        posts.append({
            "title": row["title"],
            "content": row["content"],
            "categories": [int(x) for x in row["categories"].split(",")]
        })

# Salvar como JSON
with open("posts.json", "w") as f:
    json.dump(posts, f, indent=2, ensure_ascii=False)

# Importar
importer = JSONPostImporter()
results = importer.import_from_file("posts.json")
```

---

## ⚙️ Validação

O importador valida:

✅ **Campos obrigatórios** - `title` é sempre necessário
✅ **Estrutura** - Aceita formato renderizado do WordPress
✅ **Tipos** - Converte automaticamente
✅ **Encoding** - Suporta caracteres especiais

### Desabilitar Validação

```python
# Permitir posts sem título (não recomendado)
result = importer.import_single(post, validate=False)
```

---

## 🛠️ Métodos Disponíveis

```python
# Carregar JSON
data = importer.load_json("posts.json")

# Importar post único
result = importer.import_single({"title": "...", "content": "..."})

# Importar múltiplos
results = importer.import_batch(posts_list)

# De arquivo
results = importer.import_from_file("posts.json")

# De string
results = importer.import_from_string(json_string)

# De dicionário
results = importer.import_from_dict(data)

# Exibir resumo
importer.print_summary(results)
```

---

## 📊 Resposta de Importação

### Sucesso

```python
{
    "id": 123,
    "title": "Meu Post",
    "link": "https://seusite.com/meu-post",
    "status": "draft",
    # ... outros campos do WordPress
}
```

### Erro

```python
{
    "error": "Descrição do erro",
    "title": "Título do post"
}
```

---

## 🎯 Casos de Uso

1. **Migração de Sites**
   - Exportar de um WordPress
   - Importar em outro

2. **Importação em Massa**
   - CSV → JSON → WordPress

3. **Integração com APIs Externas**
   - API → JSON → WordPress

4. **Automação**
   - Scripts Python → JSON → WordPress

5. **Sincronização**
   - Dados estruturados → JSON → Publicação Automática

---

## 🐛 Troubleshooting

**Erro: "Arquivo não encontrado"**
```python
# Verificar caminho
import os
print(os.path.exists("posts.json"))
```

**Erro: "JSON inválido"**
```python
# Validar JSON
import json
with open("posts.json") as f:
    json.load(f)  # Levanta erro se inválido
```

**Erro: "Post inválido"**
```python
# Garantir que 'title' existe
post = {"title": "Título", "content": "..."}
```

---

## 📝 Executar Exemplo

```bash
py -3 exemplo_json_import.py
```

---

## ✨ Recursos Avançados

### Normalização Automática

O importador normaliza automaticamente:

- Títulos renderizados → strings simples
- Conteúdo renderizado → HTML
- Categorias únicas → arrays
- IDs de categorias → array

### Log Detalhado

```python
import logging
logging.basicConfig(level=logging.DEBUG)
importer = JSONPostImporter()
# Agora vê todos os detalhes
```

---

## 🚀 Próximos Passos

- Use `exemplo_json_import.py` para testar
- Prepare seu JSON no formato correto
- Execute `import_from_file()` com seus dados
- Verifique no WordPress!

---

**Pronto para importar?** 🎉
