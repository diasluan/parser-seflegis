"""
Configurações do sistema - Carrega variáveis de ambiente e configurações.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Carrega variáveis de ambiente do arquivo .env
load_dotenv()

# Diretório base do projeto
BASE_DIR = Path(__file__).parent.parent.parent

# Diretório de dados
DATA_DIR = BASE_DIR / 'data'

# Configurações do banco de dados Oracle
DATABASE_URL = os.getenv('DATABASE_URL', '')

# Configurações do Azure OpenAI
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
OPENAI_API_VERSION = os.getenv('OPENAI_API_VERSION', '')
OPENAI_API_BASE = os.getenv('OPENAI_API_BASE', '')
OPENAI_DEPLOYMENT_NAME = os.getenv('OPENAI_DEPLOYMENT_NAME', '')

# Configurações do Selenium
SELENIUM_HEADLESS = os.getenv('SELENIUM_HEADLESS', 'true').lower() == 'true'
SELENIUM_WAIT_TIME = int(os.getenv('SELENIUM_WAIT_TIME', '3'))

# Configurações de processamento
MAX_WORKERS = int(os.getenv('MAX_WORKERS', '16'))
MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', '6000'))

# URLs base
BASE_LEGISLATION_URL = "https://legislacao.fazenda.rj.gov.br"

