"""
Exemplos de uso do Agente de Automação de Notícias.
Execute este arquivo para testar a automação.
"""

import logging
from automation_agent import NewsAutomationAgent

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def example_1_simple_news():
    """Exemplo 1: Publicar uma notícia simples."""
    print("\n" + "="*60)
    print("EXEMPLO 1: Publicar Notícia Simples")
    print("="*60)

    agent = NewsAutomationAgent()

    # Teste de conexão
    if not agent.test_connection():
        print("❌ Não foi possível conectar ao WordPress. Verifique as credenciais.")
        return

    # Publicar notícia simples
    post = agent.publish_simple_news(
        title="Minha Primeira Notícia",
        content="<p>Esta é uma notícia de teste publicada pelo agente de automação.</p>",
        excerpt="Uma notícia de teste",
        status="draft",  # Mude para "publish" para publicar imediatamente
    )

    print(f"\n✅ Notícia criada!")
    print(f"ID: {post.get('id')}")
    print(f"URL: {post.get('link')}")


def example_2_structured_news():
    """Exemplo 2: Publicar notícia com múltiplas seções."""
    print("\n" + "="*60)
    print("EXEMPLO 2: Publicar Notícia Estruturada")
    print("="*60)

    agent = NewsAutomationAgent()

    # Preparar seções
    sections = [
        {
            "type": "heading",
            "content": "Descoberta Científica Revolucionária",
            "level": 2,
        },
        {
            "type": "text",
            "content": "Cientistas anunciaram uma descoberta que pode revolucionar a indústria tecnológica.",
        },
        {
            "type": "heading",
            "content": "Detalhes",
            "level": 3,
        },
        {
            "type": "list",
            "items": [
                "Ponto 1 da descoberta",
                "Ponto 2 da descoberta",
                "Ponto 3 da descoberta",
            ],
            "ordered": False,
        },
        {
            "type": "text",
            "content": "Mais informações estarão disponíveis em breve.",
        },
    ]

    post = agent.publish_structured_news(
        title="Descoberta Científica",
        sections=sections,
        excerpt="Uma descoberta que muda tudo",
        status="draft",
    )

    print(f"\n✅ Notícia estruturada criada!")
    print(f"ID: {post.get('id')}")


def example_3_batch_publishing():
    """Exemplo 3: Publicar múltiplas notícias em lote."""
    print("\n" + "="*60)
    print("EXEMPLO 3: Publicar Lote de Notícias")
    print("="*60)

    agent = NewsAutomationAgent()

    news_list = [
        {
            "title": "Notícia 1: Tecnologia",
            "content": "<p>Nova tecnologia promete revolucionar o mercado.</p>",
            "excerpt": "Inovação tecnológica",
            "status": "draft",
        },
        {
            "title": "Notícia 2: Saúde",
            "content": "<p>Pesquisa mostra benefícios de um novo tratamento.</p>",
            "excerpt": "Avanço na medicina",
            "status": "draft",
        },
        {
            "title": "Notícia 3: Ambiente",
            "content": "<p>Iniciativa global reduz emissões de carbono.</p>",
            "excerpt": "Progresso ambiental",
            "status": "draft",
        },
    ]

    results = agent.publish_batch_news(news_list)

    print(f"\n✅ {len(results)} notícias processadas!")
    for idx, result in enumerate(results, 1):
        if "id" in result:
            print(f"  {idx}. ✓ Post ID: {result['id']}")
        else:
            print(f"  {idx}. ✗ Erro: {result.get('error')}")


def example_4_list_categories_and_tags():
    """Exemplo 4: Listar categorias e tags disponíveis."""
    print("\n" + "="*60)
    print("EXEMPLO 4: Listar Categorias e Tags")
    print("="*60)

    agent = NewsAutomationAgent()

    print("\n📂 CATEGORIAS DISPONÍVEIS:")
    agent.list_categories()

    print("\n🏷️  TAGS DISPONÍVEIS:")
    agent.list_tags()


def example_5_advanced_content():
    """Exemplo 5: Notícia com conteúdo avançado (código, citações, etc)."""
    print("\n" + "="*60)
    print("EXEMPLO 5: Notícia com Conteúdo Avançado")
    print("="*60)

    agent = NewsAutomationAgent()

    sections = [
        {
            "type": "heading",
            "content": "Tutorial: Criando um Agente Python",
            "level": 2,
        },
        {
            "type": "text",
            "content": "Aprenda como criar um agente de automação em Python.",
        },
        {
            "type": "heading",
            "content": "Passo 1: Configuração",
            "level": 3,
        },
        {
            "type": "code",
            "content": 'from automation_agent import NewsAutomationAgent\n\nagent = NewsAutomationAgent()\nagent.test_connection()',
            "language": "python",
        },
        {
            "type": "heading",
            "content": "Dica do Autor",
            "level": 3,
        },
        {
            "type": "quote",
            "content": "A automação economiza tempo e reduz erros.",
            "author": "João Silva",
        },
    ]

    post = agent.publish_structured_news(
        title="Tutorial de Automação",
        sections=sections,
        excerpt="Guia completo para automatizar notícias",
        status="draft",
    )

    print(f"\n✅ Notícia com conteúdo avançado criada!")
    print(f"ID: {post.get('id')}")


def main():
    """Menu principal com opções de exemplos."""
    print("\n" + "="*60)
    print("🤖 AGENTE DE AUTOMAÇÃO DE NOTÍCIAS WORDPRESS")
    print("="*60)
    print("\nEscolha um exemplo para executar:")
    print("1. Publicar notícia simples")
    print("2. Publicar notícia estruturada")
    print("3. Publicar lote de notícias")
    print("4. Listar categorias e tags")
    print("5. Publicar com conteúdo avançado")
    print("0. Executar todos os exemplos")
    print("q. Sair")

    choice = input("\nOpção: ").strip().lower()

    if choice == "1":
        example_1_simple_news()
    elif choice == "2":
        example_2_structured_news()
    elif choice == "3":
        example_3_batch_publishing()
    elif choice == "4":
        example_4_list_categories_and_tags()
    elif choice == "5":
        example_5_advanced_content()
    elif choice == "0":
        example_1_simple_news()
        example_2_structured_news()
        example_3_batch_publishing()
        example_4_list_categories_and_tags()
        example_5_advanced_content()
    elif choice == "q":
        print("Saindo...")
        return
    else:
        print("❌ Opção inválida!")

    print("\n" + "="*60)
    print("✅ Exemplo concluído!")
    print("="*60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Execução interrompida pelo usuário.")
    except Exception as e:
        logger.error(f"❌ Erro: {str(e)}")
