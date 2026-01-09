"""
Utilitários para parsing de arquivos JSON.
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Optional

from src.models.law import Law
from src.config.constants import LAW_TYPES, ORGAO_TYPES
from src.config.settings import DATA_DIR


def parse_json_to_law(json_file_path: Path) -> Optional[Law]:
    """
    Parse um arquivo JSON e cria um objeto Law.
    
    Args:
        json_file_path: Caminho para o arquivo JSON
        
    Returns:
        Law: Objeto Law criado ou None em caso de erro
    """
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Map law type to tipo_id
        law_type = data.get('Tipo da Norma Jurídica', '')
        tipo_id = LAW_TYPES.get(law_type, None)
        
        # Map orgao to orgao_id
        orgao = data.get('Órgão', '')
        orgao_id = ORGAO_TYPES.get(orgao, None)
        
        # Parse dates
        data_str = data.get('Data', '')
        data_publicacao_str = data.get('Data de publicação', '')
        
        try:
            data_date = datetime.strptime(data_str, '%Y-%m-%d').date() if data_str else None
        except ValueError:
            data_date = None
        
        try:
            data_publicacao_date = datetime.strptime(
                data_publicacao_str, '%Y-%m-%d'
            ).date() if data_publicacao_str else None
        except ValueError:
            data_publicacao_date = None
        
        # Handle ano
        ano = data.get('Ano', None)
        if isinstance(ano, str) and ano.isdigit():
            ano = int(ano)
        elif not isinstance(ano, int):
            ano = None
        
        # Create Law object
        law = Law(
            tipo_id=tipo_id,
            numero=f"{data.get('Número', '')}",
            ano=ano,
            data=data_date,
            esfera_federacao=data.get('Esfera Federação', ''),
            data_publicacao=data_publicacao_date,
            veiculo_publicacao=data.get('Veículo de publicação', ''),
            ementa=data.get('Ementa', ''),
            indexacao=data.get('Índice Remissivo', ''),
            pagina_inicio_publicacao=data.get('Página de início da publicação', ''),
            orgao_id=orgao_id
        )
        
        return law
        
    except Exception as e:
        print(f"Erro ao processar {json_file_path}: {e}")
        return None


def parse_all_json_files(data_folder: Path = None) -> list:
    """
    Processa todos os arquivos JSON do diretório de dados.
    
    Args:
        data_folder: Diretório contendo os arquivos JSON (padrão: DATA_DIR)
        
    Returns:
        list: Lista de objetos Law criados
    """
    if data_folder is None:
        data_folder = DATA_DIR
    
    json_files = [
        f for f in os.listdir(data_folder)
        if f.endswith('.json') and not f.endswith('_corrected.json')
    ]
    
    laws = []
    for json_file in json_files:
        json_path = data_folder / json_file
        law = parse_json_to_law(json_path)
        if law:
            laws.append(law)
    
    return laws

