"""
Guia de Configuração Completa do WordPress
Instruções passo a passo para preparar seu WordPress
"""

SETUP_GUIDE = """
═══════════════════════════════════════════════════════════════════════════════
🔧 GUIA DE CONFIGURAÇÃO DO WORDPRESS PARA AUTOMAÇÃO
═══════════════════════════════════════════════════════════════════════════════

PASSO 1: VERIFICAR REQUISITOS DO WORDPRESS
───────────────────────────────────────────
✓ WordPress 5.0+ (com suporte a Gutenberg/Blocos)
✓ REST API habilitada (ativada por padrão)
✓ Permissões de usuário adequadas

Para verificar: Visite https://seusite.com/wp-json/wp/v2/posts
Se receber JSON, a REST API está funcionando.


PASSO 2: CRIAR/USAR USUÁRIO COM PERMISSÕES
────────────────────────────────────────────
1. Vá para Painel WordPress > Usuários
2. Crie novo usuário OU use admin existente
3. Atribua role "Editor" ou "Administrator"
4. Role: Editor é suficiente para postar notícias
5. Role: Administrator tem permissões completas

⚠️ SEGURANÇA: Use usuário dedicado se possível
   Nome sugerido: "automation" ou "api_agent"


PASSO 3: GERAR APPLICATION PASSWORD
───────────────────────────────────
1. No painel WordPress, clique em seu nome (canto superior)
2. Selecione "Perfil"
3. Role até a seção "Senhas de Aplicativo"
4. No campo "Nome do novo aplicativo", digite: "Agente de Automação"
5. Clique em "Gerar Senha"
6. COPIE a senha gerada (tipo: ●●●● ●●●● ●●●● ●●●●)

✓ Anote:
  - Usuário: [o que você anotou no Passo 2]
  - Senha: [a senha gerada acima]

⚠️ SEGURANÇA:
  - A senha é exibida apenas uma vez
  - Se perder, gere uma nova
  - Pode ter múltiplas senhas de app
  - Revogar uma não afeta o WordPress


PASSO 4: PREPARAR CATEGORIAS E TAGS
───────────────────────────────────
1. Vá para Artigos > Categorias
2. Crie as categorias que usará (ex: Tecnologia, Saúde, etc)
3. Anote os IDs (aparecem na URL: post/edit.php?category_ID=)

4. Vá para Artigos > Tags
5. Crie as tags que usará
6. Anote os IDs

✓ Exemplos de IDs para usar depois:
  - Categoria "Tecnologia": ID=5
  - Categoria "Notícias": ID=3
  - Tag "Python": ID=12


PASSO 5: TESTAR REST API MANUALMENTE (Opcional)
─────────────────────────────────────────────────
Use CURL para testar:

# Listar categorias
curl -X GET https://seusite.com/wp-json/wp/v2/categories

# Listar posts
curl -X GET https://seusite.com/wp-json/wp/v2/posts

# Criar post (com autenticação)
curl -X POST https://seusite.com/wp-json/wp/v2/posts \\
  -u usuario:senha_app \\
  -H "Content-Type: application/json" \\
  -d '{
    "title": "Teste",
    "content": "<p>Conteúdo teste</p>",
    "status": "draft"
  }'

✓ Se receber status 201, está funcionando!


PASSO 6: CONFIGURAR ARQUIVO .env
────────────────────────────────
Na raiz do projeto, edite o arquivo .env:

WORDPRESS_URL=https://seusite.com.br
WORDPRESS_USER=seu_usuario_wordpress
PASS=sua_senha_de_aplicativo_aqui
DEFAULT_POST_STATUS=draft
DEFAULT_CATEGORY=0

⚠️ NUNCA compartilhe este arquivo!
✓ Está configurado em .gitignore


PASSO 7: TESTAR CONEXÃO DO AGENTE
──────────────────────────────────
Execute em Python:

    from automation_agent import NewsAutomationAgent
    agent = NewsAutomationAgent()
    agent.test_connection()

✓ Deve mostrar: "✅ Conexão bem-sucedida!"


PASSO 8: PUBLICAR PRIMEIRA NOTÍCIA
──────────────────────────────────
Execute:

    from automation_agent import NewsAutomationAgent
    agent = NewsAutomationAgent()
    
    post = agent.publish_simple_news(
        title="Minha Primeira Notícia",
        content="<p>Este é um teste</p>",
        status="draft"
    )
    
    print(f"Post criado: {post['id']}")

Vá ao WordPress e verifique que o post foi criado em Rascunhos.


═══════════════════════════════════════════════════════════════════════════════
✅ CONFIGURAÇÃO CONCLUÍDA!
═══════════════════════════════════════════════════════════════════════════════

Próximos passos:
1. Explore exemplos em main.py
2. Leia documentação em README.md
3. Integre com suas fontes de notícias
4. Configure scheduler para automação

═══════════════════════════════════════════════════════════════════════════════
🆘 TROUBLESHOOTING
═══════════════════════════════════════════════════════════════════════════════

PROBLEMA: "401 Unauthorized"
SOLUÇÃO: Verifique credenciais
  - Username correto?
  - Application Password copiada corretamente?
  - Regenere a senha no WordPress

PROBLEMA: "403 Forbidden"
SOLUÇÃO: Permissões insuficientes
  - Usuário tem role "Editor" ou "Administrator"?
  - Vá em Usuários e aumente permissões

PROBLEMA: "Connection refused"
SOLUÇÃO: URL incorreta
  - WORDPRESS_URL tem https:// ou http://?
  - Sem barra no final: https://seusite.com (NOT /wp-admin/)
  - Teste em navegador: https://seusite.com/wp-json/

PROBLEMA: REST API não funciona
SOLUÇÃO: Verificar ativação
  1. Vá em Painel > Configurações
  2. Procure por "REST API"
  3. Se desabilitada, habilite
  4. Ou use plugin: "REST API Enabler"

PROBLEMA: Imagens não fazem upload
SOLUÇÃO: Permissões de arquivo
  - Pasta wp-content/uploads/ tem permissões de escrita?
  - Limite de tamanho de upload: Painel > Media
  - Máximo permitido está em MAX_IMAGE_SIZE no .env


═══════════════════════════════════════════════════════════════════════════════
📚 RECURSOS ÚTEIS
═══════════════════════════════════════════════════════════════════════════════

Documentação Oficial:
- WP-REST API: https://developer.wordpress.org/rest-api/
- Application Passwords: https://developer.wordpress.org/plugins/authentication/application-passwords/
- Gutenberg Blocks: https://github.com/WordPress/gutenberg/tree/trunk/docs/reference/core-blocks

Ferramentas:
- Postman (testar API): https://www.postman.com/
- cURL (linha de comando): https://curl.se/
- Python requests: https://requests.readthedocs.io/

═══════════════════════════════════════════════════════════════════════════════
"""

if __name__ == "__main__":
    print(SETUP_GUIDE)
