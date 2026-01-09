"""
Ponto de entrada principal do sistema de parser de legislação.
"""

from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

from src.parsers import LawParser
from src.utils import get_sql_upsert_cmd
from src.config.settings import MAX_WORKERS


def process_law(parser: LawParser, url: str):
    """
    Processa uma lei individual.
    
    Args:
        parser: Instância do LawParser
        url: URL da lei
        
    Returns:
        Law: Objeto Law processado ou None
    """
    try:
        law_obj = parser.process_law(url)
        return law_obj
    except Exception as e:
        print(f"Erro ao processar lei {url}: {e}")
        return None


def process_laws_batch(urls: list, max_workers: int = None):
    """
    Processa múltiplas leis em paralelo.
    
    Args:
        urls: Lista de URLs de leis
        max_workers: Número máximo de workers (padrão: MAX_WORKERS)
        
    Returns:
        list: Lista de objetos Law processados
    """
    if max_workers is None:
        max_workers = MAX_WORKERS
    
    parser = LawParser()
    laws = []
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_url = {
            executor.submit(process_law, parser, url): url
            for url in urls
        }
        
        for future in tqdm(as_completed(future_to_url), total=len(urls)):
            law_obj = future.result()
            if law_obj:
                laws.append(law_obj)
    
    return laws


def generate_sql_commands(laws: list):
    """
    Gera comandos SQL para uma lista de leis.
    
    Args:
        laws: Lista de objetos Law
        
    Returns:
        list: Lista de comandos SQL
    """
    sql_commands = []
    for law_obj in laws:
        sql_cmd = get_sql_upsert_cmd(law_obj)
        sql_commands.append(sql_cmd)
    return sql_commands


if __name__ == "__main__":
    # Exemplo de uso
    print("Sistema de Parser de Legislação")
    print("=" * 50)
    
    # Exemplo: processar uma lista de URLs
    # urls = [
    #     "https://legislacao.fazenda.rj.gov.br/wcc/?web_id=3976004",
    #     # ... mais URLs
    # ]
    # laws = process_laws_batch(urls)
    # sql_commands = generate_sql_commands(laws)
    # for cmd in sql_commands:
    #     print(cmd)
    
    print("\nPara usar o sistema, importe as funções necessárias:")
    print("  from main import process_laws_batch, generate_sql_commands")
    print("  from src.parsers import LawParser")
    print("  from src.scrapers import LegislationScraper")

