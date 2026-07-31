# Agente de Automação de Notícias para WordPress

## ⚡ Quick Start - Comece em 3 Minutos

### Passo 1: Instalar Dependências
```bash
pip install -r requirements.txt
```

### Passo 2: Configurar Credenciais
1. No WordPress, vá em **Usuários > Seu Perfil**
2. Role até **Senhas de Aplicativo**
3. Clique em **Gerar Senha**
4. Copie a senha gerada

Edite o arquivo `.env`:
```env
WORDPRESS_URL=https://seusite.com.br
WORDPRESS_USER=seu_usuario
PASS=senha_do_aplicativo_copiada
```

### Passo 3: Testar Conexão
```python
from automation_agent import NewsAutomationAgent

agent = NewsAutomationAgent()
agent.test_connection()  # ✓ Deve mostrar sucesso
```

Antes de publicar, valide também os testes locais:

```bash
python -m unittest discover -s tests -v
```

### Passo 4: Publicar Primeira Notícia
```python
from automation_agent import NewsAutomationAgent

agent = NewsAutomationAgent()

# Publicar notícia em rascunho
post = agent.publish_simple_news(
    title="Minha Primeira Notícia",
    content="<p>Conteúdo da notícia</p>",
    status="draft"
)

print(f"✓ Notícia criada: {post['id']}")
```

Para importar `post.json`, rode primeiro apenas a prévia:

```bash
python postar_de_json.py post.json
```

## 📚 Próximos Passos

- Explore `main.py` para exemplos mais complexos
- Leia o [README.md](README.md) completo para documentação detalhada
- Teste com seu próprio conteúdo
- Integre com suas fontes de notícias

## 🔑 Conceitos-Chave

| Conceito | O que é |
|----------|---------|
| **Gutenberg** | Editor de blocos do WordPress (formato HTML especial) |
| **REST API** | Interface para comunicar com WordPress via JSON |
| **Application Password** | Senha segura específica para automação |
| **Endpoint** | URL da API (ex: `/wp/v2/posts`) |

## 🆘 Ajuda

| Erro | Solução |
|------|---------|
| `401 Unauthorized` | Verifique credenciais no `.env` |
| `403 Forbidden` | Usuário precisa de permissão de "Editor" |
| `Connection refused` | Verifique `WORDPRESS_URL` |

## 📞 Contato

Para mais informações sobre a WP-REST API:
- [Documentação Oficial](https://developer.wordpress.org/rest-api/)
- [Gutenberg Block Reference](https://github.com/WordPress/gutenberg)

---

**Pronto para começar? Execute `python main.py` 🚀**
