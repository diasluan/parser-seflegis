"""
Serviço de integração com Azure OpenAI.
"""

import json
from openai import AzureOpenAI
from src.config.settings import (
    OPENAI_API_KEY,
    OPENAI_API_VERSION,
    OPENAI_API_BASE,
    OPENAI_DEPLOYMENT_NAME
)
from src.ai.prompts import (
    get_extraction_prompt,
    get_correction_prompt,
    get_orgao_determination_prompt
)


class AIService:
    """Serviço para interação com Azure OpenAI."""
    
    def __init__(self):
        """Inicializa o cliente Azure OpenAI."""
        self.client = AzureOpenAI(
            api_key=OPENAI_API_KEY,
            api_version=OPENAI_API_VERSION,
            azure_endpoint=OPENAI_API_BASE
        )
        self.deployment_name = OPENAI_DEPLOYMENT_NAME
    
    def extract_law_data(self, content: str) -> dict:
        """
        Extrai dados estruturados de uma lei usando IA.
        
        Args:
            content: Texto da lei
            
        Returns:
            dict: Dados extraídos em formato JSON
        """
        prompt = get_extraction_prompt(content)
        
        response = self.client.chat.completions.create(
            model=self.deployment_name,
            messages=[{"role": "user", "content": prompt}],
        )
        
        result = json.loads(response.choices[0].message.content)
        return result
    
    def correct_law_data(self, content: str, original_json: dict) -> dict:
        """
        Corrige dados extraídos comparando com o texto original.
        
        Args:
            content: Texto da lei
            original_json: JSON original extraído
            
        Returns:
            dict: JSON corrigido
        """
        prompt = get_correction_prompt(content, original_json)
        
        response = self.client.chat.completions.create(
            model=self.deployment_name,
            messages=[{"role": "user", "content": prompt}],
        )
        
        result = json.loads(response.choices[0].message.content)
        return result
    
    def determine_orgao(self, content: str, corrected_json: dict) -> str:
        """
        Determina o órgão responsável pela lei.
        
        Args:
            content: Texto da lei
            corrected_json: JSON corrigido
            
        Returns:
            str: Nome do órgão ou None
        """
        prompt = get_orgao_determination_prompt(content, corrected_json)
        
        response = self.client.chat.completions.create(
            model=self.deployment_name,
            messages=[{"role": "user", "content": prompt}],
        )
        
        result = response.choices[0].message.content.strip()
        
        # Handle null/empty responses
        if result.lower() in ['null', 'none', '']:
            return None
        
        return result

