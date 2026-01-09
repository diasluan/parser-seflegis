# Parser de Legislação

Sistema automatizado para extração, processamento e armazenamento de informações estruturadas de legislação brasileira, com foco em normas jurídicas do estado do Rio de Janeiro.

## 📋 Índice

- [Visão Geral](#visão-geral)
- [Características](#características)
- [Estrutura do Projeto](#estrutura-do-projeto)
- [Requisitos](#requisitos)
- [Instalação](#instalação)
- [Configuração](#configuração)
- [Uso](#uso)
- [Arquitetura](#arquitetura)
- [Módulos Principais](#módulos-principais)
- [Exemplos de Uso](#exemplos-de-uso)
- [Contribuindo](#contribuindo)
- [Licença](#licença)

## 🎯 Visão Geral

Este projeto é um sistema completo de processamento de legislação que:

- **Coleta** URLs de legislação do site da SEFAZ-RJ
- **Extrai** conteúdo de documentos (HTML, PDF, DOC, DOCX)
- **Processa** textos usando inteligência artificial (Azure OpenAI)
- **Estrutura** dados em formato JSON
- **Armazena** informações em banco de dados Oracle
- **Gera** comandos SQL para inserção/atualização

O sistema utiliza técnicas avançadas de processamento de linguagem natural para extrair informações estruturadas de documentos legais, incluindo tipo de norma, número, data, órgão responsável, ementa, e muito mais.

## ✨ Características

- 🔍 **Web Scraping Inteligente**: Coleta automática de URLs de legislação
- 🤖 **Processamento com IA**: Extração de dados usando Azure OpenAI
- 💾 **Sistema de Cache**: Evita reprocessamento desnecessário
- 🗄️ **Integração com Oracle**: Armazenamento em banco de dados
- 📄 **Suporte a Múltiplos Formatos**: HTML, PDF, DOC, DOCX
- ⚡ **Processamento Paralelo**: Processamento simultâneo de múltiplas leis
- 🔄 **Validação e Correção**: Sistema de validação em duas etapas
- 📊 **Geração de SQL**: Comandos MERGE automáticos

## 📁 Estrutura do Projeto

```
parser/
├── src/
│   ├── __init__.py
│   ├── ai/                    # Serviços de IA
│   │   ├── __init__.py
│   │   ├── service.py         # Serviço Azure OpenAI
│   │   └── prompts.py         # Prompts para extração
│   ├── cache/                 # Gerenciamento de cache
│   │   ├── __init__.py
│   │   └── manager.py         # Gerenciador de cache
│   ├── config/                # Configurações
│   │   ├── __init__.py
│   │   ├── constants.py       # Constantes (tipos de leis, órgãos)
│   │   └── settings.py        # Configurações do sistema
│   ├── database/              # Banco de dados
│   │   ├── __init__.py
│   │   └── connection.py     # Conexão Oracle
│   ├── models/                # Modelos de dados
│   │   ├── __init__.py
│   │   └── law.py            # Modelo Law
│   ├── parsers/               # Parsers
│   │   ├── __init__.py
│   │   └── law_parser.py     # Parser principal
│   ├── scrapers/              # Scrapers
│   │   ├── __init__.py
│   │   └── legislation_scraper.py  # Scraper de legislação
│   └── utils/                 # Utilitários
│       ├── __init__.py
│       ├── json_parser.py     # Parser de JSON
│       └── sql_generator.py    # Gerador de SQL
├── data/                      # Dados e cache
├── tests/                     # Testes
├── scripts/                   # Scripts auxiliares
├── docs/                      # Documentação
├── main.py                    # Ponto de entrada
├── requirements.txt           # Dependências
└── README.md                  # Este arquivo
```

## 🔧 Requisitos

### Software

- Python 3.8 ou superior
- Oracle Database (para armazenamento)
- Chrome/Chromium (para Selenium)

### Bibliotecas Python

Todas as dependências estão listadas em `requirements.txt`:

- `openai` - Cliente Azure OpenAI
- `selenium` - Automação de navegador
- `beautifulsoup4` - Parsing HTML
- `sqlalchemy` - ORM para banco de dados
- `cx_Oracle` - Driver Oracle
- `python-dotenv` - Gerenciamento de variáveis de ambiente
- `PyMuPDF` - Processamento de PDFs
- `python-docx` - Processamento de documentos Word
- `tqdm` - Barras de progresso

## 🚀 Instalação

1. **Clone o repositório** (ou navegue até o diretório do projeto):
```bash
cd /Users/luandias/Dev/parser
```

2. **Crie um ambiente virtual** (recomendado):
```bash
python3 -m venv venv
source venv/bin/activate  # No Windows: venv\Scripts\activate
```

3. **Instale as dependências**:
```bash
pip install -r requirements.txt
```

4. **Instale o ChromeDriver** (se ainda não tiver):
```bash
# macOS (com Homebrew)
brew install chromedriver

# Ou baixe manualmente de https://chromedriver.chromium.org/
```

## ⚙️ Configuração

1. **Crie um arquivo `.env`** na raiz do projeto:

```env
# Azure OpenAI
OPENAI_API_KEY=sua_chave_api
OPENAI_API_VERSION=2024-02-15-preview
OPENAI_API_BASE=https://seu-recurso.openai.azure.com/
OPENAI_DEPLOYMENT_NAME=nome_do_deployment

# Banco de Dados Oracle
# Formato: username|password|host|service_name
DATABASE_URL=usuario|senha|host:porta|servico

# Selenium (opcional)
SELENIUM_HEADLESS=true
SELENIUM_WAIT_TIME=3

# Processamento (opcional)
MAX_WORKERS=16
MAX_CONTENT_LENGTH=6000
```

2. **Crie o diretório de dados** (se não existir):
```bash
mkdir -p data
```

## 📖 Uso

### Uso Básico

```python
from src.parsers import LawParser

# Criar instância do parser
parser = LawParser()

# Processar uma lei
url = "https://legislacao.fazenda.rj.gov.br/wcc/?web_id=3976004"
law = parser.process_law(url)

if law:
    print(f"Lei processada: {law.numero}/{law.ano}")
    print(f"SQL: {law.get_sql_cmd()}")
```

### Processamento em Lote

```python
from main import process_laws_batch, generate_sql_commands

# Lista de URLs
urls = [
    "https://legislacao.fazenda.rj.gov.br/wcc/?web_id=3976004",
    "https://legislacao.fazenda.rj.gov.br/wcc/?web_id=558041",
    # ... mais URLs
]

# Processar em paralelo
laws = process_laws_batch(urls)

# Gerar comandos SQL
sql_commands = generate_sql_commands(laws)
for cmd in sql_commands:
    print(cmd)
```

### Coleta de URLs

```python
from src.scrapers import LegislationScraper

# Criar scraper
with LegislationScraper() as scraper:
    # Coletar todas as URLs de leis
    law_urls = scraper.get_all_law_links()
    print(f"Encontradas {len(law_urls)} leis")
```

### Processamento de Arquivos JSON

```python
from src.utils import parse_all_json_files

# Processar todos os JSONs do diretório data/
laws = parse_all_json_files()

print(f"Processadas {len(laws)} leis")
for law in laws:
    print(f"  - {law.numero}/{law.ano}")
```

## 🏗️ Arquitetura

O sistema segue uma arquitetura modular e bem organizada:

### Fluxo de Processamento

1. **Coleta**: O scraper coleta URLs de legislação
2. **Extração**: O conteúdo é extraído (HTML/PDF/DOC)
3. **Limpeza**: O texto é limpo e preparado
4. **IA - Extração**: Primeira passagem com IA para extrair dados
5. **IA - Correção**: Segunda passagem para validar e corrigir
6. **IA - Órgão**: Determinação específica do órgão responsável
7. **Cache**: Dados são salvos em cache para evitar reprocessamento
8. **Modelo**: Dados são convertidos em objeto Law
9. **SQL**: Comando SQL é gerado para inserção/atualização

### Componentes Principais

- **LawParser**: Orquestra todo o processo de parsing
- **AIService**: Gerencia chamadas à API de IA
- **CacheManager**: Gerencia cache de respostas
- **LegislationScraper**: Coleta URLs e conteúdo
- **Law Model**: Representa uma lei no banco de dados

## 📦 Módulos Principais

### `src/parsers/law_parser.py`

Parser principal que orquestra todo o processo:
- Busca conteúdo de URLs
- Limpa e prepara texto
- Chama serviços de IA
- Converte para objeto Law

### `src/ai/service.py`

Serviço de integração com Azure OpenAI:
- Extração inicial de dados
- Correção e validação
- Determinação de órgão

### `src/scrapers/legislation_scraper.py`

Scraper para coleta de legislação:
- Coleta URLs de categorias
- Extrai links de leis
- Suporta HTML, PDF, DOC, DOCX

### `src/models/law.py`

Modelo de dados para representar uma lei:
- Mapeamento para tabela Oracle
- Geração de comandos SQL MERGE

### `src/config/constants.py`

Constantes do sistema:
- Tipos de normas jurídicas
- Órgãos governamentais
- Valores permitidos

## 💡 Exemplos de Uso

### Exemplo 1: Processar uma Lei Específica

```python
from src.parsers import LawParser

parser = LawParser()
url = "https://legislacao.fazenda.rj.gov.br/wcc/?web_id=3976004"
law = parser.process_law(url)

if law:
    print(f"Tipo: {law.tipo_id}")
    print(f"Número: {law.numero}")
    print(f"Ano: {law.ano}")
    print(f"Órgão: {law.orgao_id}")
```

### Exemplo 2: Processar Múltiplas Leis com Progresso

```python
from main import process_laws_batch
from tqdm import tqdm

urls = [
    "https://legislacao.fazenda.rj.gov.br/wcc/?web_id=3976004",
    # ... mais URLs
]

laws = process_laws_batch(urls, max_workers=8)
print(f"Processadas {len(laws)} leis com sucesso")
```

### Exemplo 3: Gerar Script SQL

```python
from src.utils import get_sql_upsert_cmd
from src.parsers import LawParser

parser = LawParser()
law = parser.process_law("URL_AQUI")

if law:
    sql = get_sql_upsert_cmd(law)
    with open("output.sql", "w") as f:
        f.write(sql)
```

### Exemplo 4: Usar Cache

O sistema usa cache automaticamente. Se uma URL já foi processada, os dados são carregados do cache:

```python
from src.parsers import LawParser

parser = LawParser()

# Primeira vez: processa e salva no cache
law1 = parser.process_law("URL_AQUI")

# Segunda vez: carrega do cache (muito mais rápido)
law2 = parser.process_law("URL_AQUI")
```

## 🔍 Tipos de Normas Suportadas

O sistema suporta os seguintes tipos de normas jurídicas:

- Decreto
- Lei
- Lei Complementar
- Resolução
- Resolução Conjunta
- Portaria
- Portaria Conjunta
- Instrução Normativa
- Parecer Normativo
- E muitos outros...

Veja `src/config/constants.py` para a lista completa.

## 🗄️ Banco de Dados

O sistema armazena dados na tabela `SEFLEGIS.NORMA_NORMAJURIDICA` do Oracle.

### Estrutura da Tabela

- `id`: Chave primária
- `tipo_id`: ID do tipo de norma
- `numero`: Número da norma
- `ano`: Ano da norma
- `data`: Data da norma
- `esfera_federacao`: Esfera (F/E/M)
- `data_publicacao`: Data de publicação
- `veiculo_publicacao`: Veículo de publicação
- `ementa`: Ementa
- `indexacao`: Índice remissivo
- `pagina_inicio_publicacao`: Página de início
- `orgao_id`: ID do órgão responsável

## 🐛 Troubleshooting

### Erro: "ChromeDriver not found"

Instale o ChromeDriver:
```bash
brew install chromedriver  # macOS
# Ou baixe de https://chromedriver.chromium.org/
```

### Erro: "DATABASE_URL não está configurada"

Verifique se o arquivo `.env` existe e contém a variável `DATABASE_URL` no formato correto:
```
DATABASE_URL=usuario|senha|host:porta|servico
```

### Erro: "OPENAI_API_KEY não encontrada"

Configure as credenciais do Azure OpenAI no arquivo `.env`.

### Erro ao processar PDFs

Instale o PyMuPDF:
```bash
pip install PyMuPDF
```

## 🤝 Contribuindo

Contribuições são bem-vindas! Para contribuir:

1. Faça um fork do projeto
2. Crie uma branch para sua feature (`git checkout -b feature/NovaFeature`)
3. Commit suas mudanças (`git commit -am 'Adiciona nova feature'`)
4. Push para a branch (`git push origin feature/NovaFeature`)
5. Abra um Pull Request

## 📝 Licença

Este projeto é de uso interno. Todos os direitos reservados.

## 📞 Suporte

Para questões ou problemas, entre em contato com a equipe de desenvolvimento.

---

**Desenvolvido com ❤️ para processamento eficiente de legislação brasileira**

