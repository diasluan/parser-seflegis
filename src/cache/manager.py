"""
Gerenciamento de cache para respostas da API de IA.
"""

import json
import hashlib
from pathlib import Path
from src.config.settings import DATA_DIR


class CacheManager:
    """Gerencia o cache de respostas da API de IA."""
    
    def __init__(self, cache_dir: Path = None):
        """
        Inicializa o gerenciador de cache.
        
        Args:
            cache_dir: Diretório onde os arquivos de cache serão armazenados.
                      Se None, usa o diretório 'data' padrão.
        """
        self.cache_dir = cache_dir or DATA_DIR
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def get_cache_path(self, url: str) -> Path:
        """
        Gera o caminho do arquivo de cache para uma URL.
        
        Args:
            url: URL da lei a ser cacheada
            
        Returns:
            Path: Caminho do arquivo de cache
        """
        url_hash = hashlib.md5(url.encode(), usedforsecurity=False).hexdigest()
        return self.cache_dir / f"{url_hash}.json"
    
    def load_from_cache(self, url: str) -> dict:
        """
        Carrega dados do cache se existirem.
        
        Args:
            url: URL da lei
            
        Returns:
            dict: Dados cacheados ou None se não existirem
        """
        cache_path = self.get_cache_path(url)
        if cache_path.exists():
            try:
                with open(cache_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Erro ao carregar cache para {url}: {e}")
        return None
    
    def save_to_cache(self, url: str, data: dict):
        """
        Salva dados no cache.
        
        Args:
            url: URL da lei
            data: Dados a serem salvos
        """
        cache_path = self.get_cache_path(url)
        try:
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Erro ao salvar cache para {url}: {e}")
    
    def save_corrected_cache(self, url: str, data: dict):
        """
        Salva versão corrigida dos dados no cache.
        
        Args:
            url: URL da lei
            data: Dados corrigidos a serem salvos
        """
        cache_path = self.get_cache_path(url)
        corrected_path = cache_path.parent / f"{cache_path.stem}_corrected.json"
        try:
            with open(corrected_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Erro ao salvar cache corrigido para {url}: {e}")

