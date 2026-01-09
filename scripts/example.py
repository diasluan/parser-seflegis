"""
Script de exemplo demonstrando o uso do sistema de parser de legislação.
"""

from src.parsers import LawParser
from src.scrapers import LegislationScraper
from src.utils import get_sql_upsert_cmd, parse_all_json_files
from main import process_laws_batch, generate_sql_commands


def example_single_law():
    """Exemplo: Processar uma única lei."""
    print("=" * 60)
    print("Exemplo 1: Processar uma única lei")
    print("=" * 60)
    
    parser = LawParser()
    url = "https://legislacao.fazenda.rj.gov.br/wcc/?web_id=3976004"
    
    print(f"Processando: {url}")
    law = parser.process_law(url)
    
    if law:
        print(f"\n✓ Lei processada com sucesso!")
        print(f"  Número: {law.numero}")
        print(f"  Ano: {law.ano}")
        print(f"  Tipo ID: {law.tipo_id}")
        print(f"  Órgão ID: {law.orgao_id}")
    else:
        print("\n✗ Erro ao processar lei")


def example_batch_processing():
    """Exemplo: Processar múltiplas leis em lote."""
    print("\n" + "=" * 60)
    print("Exemplo 2: Processar múltiplas leis em lote")
    print("=" * 60)
    
    urls = [
        "https://legislacao.fazenda.rj.gov.br/wcc/?web_id=3976004",
        "https://legislacao.fazenda.rj.gov.br/wcc/?web_id=558041",
    ]
    
    print(f"Processando {len(urls)} leis...")
    laws = process_laws_batch(urls, max_workers=2)
    
    print(f"\n✓ Processadas {len(laws)} leis com sucesso")
    
    # Gerar comandos SQL
    sql_commands = generate_sql_commands(laws)
    print(f"✓ Gerados {len(sql_commands)} comandos SQL")


def example_scraping():
    """Exemplo: Coletar URLs de legislação."""
    print("\n" + "=" * 60)
    print("Exemplo 3: Coletar URLs de legislação")
    print("=" * 60)
    
    with LegislationScraper() as scraper:
        print("Coletando links de categorias...")
        category_links = scraper.get_category_links()
        print(f"✓ Encontradas {len(category_links)} categorias")
        
        if category_links:
            print(f"\nColetando leis da primeira categoria...")
            law_links = scraper.get_law_links_from_category(category_links[0])
            print(f"✓ Encontradas {len(law_links)} leis nesta categoria")


def example_json_parsing():
    """Exemplo: Processar arquivos JSON existentes."""
    print("\n" + "=" * 60)
    print("Exemplo 4: Processar arquivos JSON")
    print("=" * 60)
    
    print("Processando arquivos JSON do diretório data/...")
    laws = parse_all_json_files()
    
    print(f"✓ Processadas {len(laws)} leis de arquivos JSON")
    
    if laws:
        print(f"\nPrimeira lei:")
        law = laws[0]
        print(f"  Número: {law.numero}")
        print(f"  Ano: {law.ano}")
        
        # Gerar SQL
        sql = get_sql_upsert_cmd(law)
        print(f"\n✓ Comando SQL gerado ({len(sql)} caracteres)")


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("EXEMPLOS DE USO DO SISTEMA DE PARSER DE LEGISLAÇÃO")
    print("=" * 60)
    
    # Descomente os exemplos que deseja executar
    
    # example_single_law()
    # example_batch_processing()
    # example_scraping()
    # example_json_parsing()
    
    print("\n" + "=" * 60)
    print("Para executar os exemplos, descomente as funções em scripts/example.py")
    print("=" * 60)

