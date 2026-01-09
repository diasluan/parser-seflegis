"""
Parser principal para processar leis e extrair informações estruturadas.
"""

import re
from datetime import datetime
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
import time

from src.models.law import Law
from src.config.constants import LAW_TYPES, ORGAO_TYPES
from src.config.settings import SELENIUM_HEADLESS, SELENIUM_WAIT_TIME, MAX_CONTENT_LENGTH
from src.ai.service import AIService
from src.cache.manager import CacheManager


class LawParser:
    """Parser para processar leis e extrair informações estruturadas."""
    
    def __init__(self):
        """Inicializa o parser com serviços de IA e cache."""
        self.ai_service = AIService()
        self.cache_manager = CacheManager()
    
    def fetch_law_content(self, url: str) -> str:
        """
        Busca o conteúdo de uma lei a partir de uma URL usando Selenium.
        
        Args:
            url: URL da lei
            
        Returns:
            str: Texto extraído da página ou None em caso de erro
        """
        try:
            options = Options()
            if SELENIUM_HEADLESS:
                options.add_argument('--headless')
            options.add_argument('--disable-gpu')
            driver = webdriver.Chrome(options=options)
            driver.get(url)
            time.sleep(SELENIUM_WAIT_TIME)
            html = driver.page_source
            driver.quit()
            soup = BeautifulSoup(html, 'html.parser')
            return soup.get_text()
        except Exception as e:
            print(f"Erro ao buscar conteúdo da lei: {e}")
            return None
    
    def clean_content(self, content: str) -> str:
        """
        Limpa o conteúdo extraído removendo boilerplate e formatação desnecessária.
        
        Args:
            content: Conteúdo bruto
            
        Returns:
            str: Conteúdo limpo
        """
        # Remove footer e header boilerplate
        foot_idx = content.find("Av. Presidente Vargas")
        if foot_idx != -1:
            content = content[:foot_idx].strip()
        
        # Remove menu e navegação
        content = content.replace(
            '\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n \n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n \n      WCC –       Legislação - Secretaria de Estado de Fazenda do Rio de Janeiro\n    \n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n            Legislação          \n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\nBuscar por "\n" em\n                                  Legislação                                \n\nBuscar por "\n" em Fazenda RJ\n                                \n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n            Legislação          \n\n\n\n\n\n                    Menu Legislação \n\n\nInício\nEstadual\nFederal\nTributária básica\nFinanceira básica\nÍndice remissivo\n \n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\nAv. Presidente Vargas, nº 670, Rio de Janeiro / RJ - 20071-001\n\n\n\n\n\nTelefonia Geral\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\nMenu\n\n\n\nTelefonia Geral\n\n\n(21) 2334-2584\n\n\n(21) 2334-4931\n\n\n(21) 2334-2629\n\n\n(21) 2334-2620\n\n\n(21) 2334-4637\n\n\n(21) 2334-4440\n\n\n\n\n\n\n\n\n\n\n\n\nMenu\n\n\n\n\n\nInício\n\n\n            Canais de Atendimento\n            \n\n\n\nNossos\n            Serviços\n\n\nNossos Sites\n\n\n            Institucional\n            \n\n\n\nOuvidoria\n\n\nTransparência\n\n\nLei Geral de\n            Proteção de Dados (LGPD)\n\n\nLogin\n\n\nPolítica\n            de Segurança da Informação\n\n\n\n\n\n\n\n\n\nMenu\n\n\n\nInstitucional\n\n\nConheça a SEFAZ-RJ\n\n\nQuem é quem\n\n\nRepartições\n          Fazendárias\n\n\nEstrutura\n\n\nImprensa\n\n\nNotícias\n\n\n\n\n\nMenu\n\n\n\n\n\nCanais de Atendimento\n\n\nAgendar\n              atendimento\n              presencial\n\n\nFale conosco\n\n\nRepartições\n              fazendárias\n\n\n\n              Telefonia geral\n              \n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\nBuscar por "\n" em\n                  Legislação                \n\nBuscar por "\n" em Fazenda RJ\n                \n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n\n',
            ''
        )
        
        # Remove tudo antes do título da lei
        title_match = re.search(
            r'^(?:LEI|DECRETO|PORTARIA|RESOLUÇÃO|INSTRUÇÃO NORMATIVA|PARECER NORMATIVO|CONVÊNIO|TERMO DE COMPROMISSO)\b.*\n',
            content,
            flags=re.IGNORECASE
        )
        if title_match:
            start_idx = title_match.start()
            content = content[start_idx:]
        
        # Limita o tamanho do conteúdo
        if len(content) > MAX_CONTENT_LENGTH:
            content = content[:MAX_CONTENT_LENGTH]
        
        return content
    
    def parse_law_with_ai(self, content: str, url: str = None) -> dict:
        """
        Extrai informações estruturadas de uma lei usando IA.
        
        Args:
            content: Texto da lei
            url: URL da lei (opcional, para cache)
            
        Returns:
            dict: Dados extraídos ou None em caso de erro
        """
        try:
            # Tenta carregar do cache
            if url:
                cached_data = self.cache_manager.load_from_cache(url)
                if cached_data:
                    return cached_data
            
            # Extrai dados iniciais
            result = self.ai_service.extract_law_data(content)
            
            # Corrige os dados
            result = self.ai_service.correct_law_data(content, result)
            
            # Salva versão corrigida no cache
            if url:
                self.cache_manager.save_corrected_cache(url, result)
            
            # Determina o órgão
            orgao = self.ai_service.determine_orgao(content, result)
            if orgao:
                result['Órgão'] = orgao
            elif 'Órgão' not in result:
                result['Órgão'] = None
            
            # Salva no cache
            if url:
                self.cache_manager.save_to_cache(url, result)
            
            return result
        except Exception as e:
            print(f"Erro ao processar lei com IA: {e}\nurl: {url}")
            return None
    
    def get_law_object(self, law_data: dict) -> Law:
        """
        Converte dados extraídos em um objeto Law.
        
        Args:
            law_data: Dicionário com dados da lei
            
        Returns:
            Law: Objeto Law criado
        """
        data = datetime.strptime(law_data['Data'], '%Y-%m-%d').date()
        data_publicacao = datetime.strptime(law_data['Data de publicação'], '%Y-%m-%d').date()
        tipo_id = LAW_TYPES[law_data['Tipo da Norma Jurídica']]
        
        # Handle Órgão field - it's optional
        orgao_id = None
        if 'Órgão' in law_data and law_data['Órgão']:
            orgao_id = ORGAO_TYPES.get(law_data['Órgão'])
        
        law = Law(
            tipo_id=tipo_id,
            numero=f"'{law_data['Número']}'",
            ano=law_data['Ano'],
            data=data,
            data_publicacao=data_publicacao,
            esfera_federacao=law_data['Esfera Federação'][0],
            veiculo_publicacao=law_data['Veículo de publicação'],
            ementa=law_data['Ementa'].replace("'", "''"),
            indexacao=law_data['Índice Remissivo'].replace('SEFAZ', ''),
            pagina_inicio_publicacao=law_data.get('Página de início da publicação', ''),
            orgao_id=orgao_id
        )
        
        return law
    
    def process_law(self, url: str) -> Law:
        """
        Processa uma lei completa: busca, extrai e retorna objeto Law.
        
        Args:
            url: URL da lei
            
        Returns:
            Law: Objeto Law processado ou None em caso de erro
        """
        content = self.fetch_law_content(url)
        if not content:
            return None
        
        content = self.clean_content(content)
        
        law_data = self.parse_law_with_ai(content, url)
        if not law_data:
            return None
        
        return self.get_law_object(law_data)

