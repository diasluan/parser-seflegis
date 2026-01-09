"""
Prompts para uso com a API de IA (Azure OpenAI).
"""

import json
from src.config.constants import LAW_TYPES, ORGAO_TYPES


def get_extraction_prompt(content: str) -> str:
    """
    Gera o prompt para extração inicial de dados da lei.
    
    Args:
        content: Texto da lei
        
    Returns:
        str: Prompt formatado
    """
    law_types_list = ', '.join(sorted(LAW_TYPES.keys()))
    orgao_list = ', '.join(sorted(ORGAO_TYPES.keys()))
    
    return f"""
Você é um especialista jurídico especializado em direito brasileiro.
Analise o seguinte texto de lei brasileira e extraia as seguintes informações em formato JSON:
- Tipo da Norma Jurídica (deve ser um dos seguintes: {law_types_list})

IMPORTANTE: Preste atenção especial às diferenças entre tipos similares:
- "Resolução" e "Resolução Conjunta" são tipos DIFERENTES - identifique corretamente qual é qual
- "Portaria" e "Portaria Conjunta" são tipos DIFERENTES - identifique corretamente qual é qual
- Se o texto mencionar "Conjunta" ou "Conjunto", use o tipo correspondente com "Conjunta"
- Se não mencionar "Conjunta" ou "Conjunto", use o tipo simples (sem "Conjunta")
- Número (deve ser um número com separador de milhares, ex.: 1.000 ou 1.000.000, deve ser um número formatado como string, incluindo aspas)
- Ano
- Data (no formato ISO 8601, ex.: YYYY-MM-DD)
- Esfera Federação (deve ser um dos seguintes: F (Federal), E (Estadual), M (Municipal))
- Data de publicação (no formato ISO 8601, ex.: YYYY-MM-DD)
- Veículo de publicação (deve ser um dos seguintes: D.O.E., D.O.U., D.O.E. Extra, D.J.E., D.O.L., D.O.M.)
- Ementa
- Índice Remissivo (extraia apenas o valor real do índice, ignorando quaisquer letras precedentes; por exemplo, se o texto diz "Índice Remissivo: Letra I - ICMS, Letra P - Projetos Culturais", extraia apenas "'ICMS';'Projetos Culturais'". Devem ser strings separadas por ponto e vírgula. Não invente valores de índice, se o índice não estiver presente, deixe em branco)
- Página de início da publicação (extraia o número da página onde a lei foi publicada, se disponível)
- Órgão (Obrigatório). Geralmente vem logo após o nome da lei, por exemplo: 
1. PORTARIA DGAF N.º 190 DE 16 DE NOVEMBRO DE 2009 - O órgão neste caso é DGAF. 
2. PORTARIA SUPAFI Nº 150 DE 07 DE DEZEMBRO DE 2018 - O órgão neste caso é SUPAFI. Deve ser um dos seguintes se presente: {orgao_list})

Retorne apenas o objeto JSON com essas chaves e nenhum texto adicional, sem aspas, sem crases, sem 'json' ou '```json' ou '```'.

Texto da lei:
```
{content}
```
"""


def get_correction_prompt(content: str, original_json: dict) -> str:
    """
    Gera o prompt para correção dos dados extraídos.
    
    Args:
        content: Texto da lei
        original_json: JSON original extraído
        
    Returns:
        str: Prompt formatado
    """
    orgao_list = ', '.join(sorted(ORGAO_TYPES.keys()))
    
    return f"""
Você é um especialista jurídico especializado em direito brasileiro e um validador meticuloso de dados.
Você receberá:
1. O texto completo de uma lei brasileira.
2. Um objeto JSON com campos extraídos desta lei (veja abaixo).

Sua tarefa é verificar cuidadosamente cada campo no JSON em relação ao texto da lei. Para cada campo, se o valor no JSON estiver incorreto, ausente ou inconsistente com o texto da lei, corrija-o. Se o valor estiver correto, mantenha-o. Se um valor não puder ser encontrado no texto, defina-o como null ou uma string vazia conforme apropriado. 

IMPORTANTE: Preste atenção especial às diferenças entre tipos similares:
- "Resolução" e "Resolução Conjunta" são tipos DIFERENTES - identifique corretamente qual é qual
- "Portaria" e "Portaria Conjunta" são tipos DIFERENTES - identifique corretamente qual é qual
- Se o texto mencionar "Conjunta" ou "Conjunto", use o tipo correspondente com "Conjunta"
- Se não mencionar "Conjunta" ou "Conjunto", use o tipo simples (sem "Conjunta")

Preste atenção especial ao campo 'Órgão': ele é obrigatório e deve corresponder exatamente ao que aparece no texto da lei, e deve ser um dos valores permitidos. Ele sempre vem logo após o nome da lei, por exemplo: 
1. PORTARIA DGAF N.º 190 DE 16 DE NOVEMBRO DE 2009 - O órgão neste caso é DGAF. 
2. PORTARIA SUPAFI Nº 150 DE 07 DE DEZEMBRO DE 2018 - O órgão neste caso é SUPAFI. 
Deve ser um dos seguintes: {orgao_list}. Apenas leis do tipo Resolução podem ter órgão SEFAZ). Não invente ou alucine valores.

Retorne APENAS o objeto JSON corrigido, com as mesmas chaves do JSON de entrada, e nenhum comentário adicional, sem markdown, sem crases, sem 'json' ou '```json' ou '```'.

Texto da lei:
```
{content}
```

JSON original extraído:
{json.dumps(original_json, ensure_ascii=False, indent=2)}
"""


def get_orgao_determination_prompt(content: str, corrected_json: dict) -> str:
    """
    Gera o prompt para determinação do órgão.
    
    Args:
        content: Texto da lei
        corrected_json: JSON corrigido
        
    Returns:
        str: Prompt formatado
    """
    orgao_list = ', '.join(sorted(ORGAO_TYPES.keys()))
    
    return f"""
Você é um especialista jurídico especializado em órgãos e entidades governamentais brasileiras.

Sua tarefa é analisar o texto da lei e determinar o "Órgão" (órgão/entidade governamental) que emitiu esta lei.

DEFINIÇÃO DE "ÓRGÃO":
- "Órgão" refere-se ao departamento, agência ou entidade governamental específica que tem autoridade para emitir este tipo de lei
- Geralmente é mencionado no título ou cabeçalho da lei, logo após o tipo de lei
- Por exemplo: "PORTARIA DGAF N.º 190" - o órgão é "DGAF"

REQUISITOS:
1. Órgão é absolutamente obrigatório para todas as leis.

2. O "Órgão" nunca deve ser null ou vazio

3. O "Órgão" deve ser um destes valores exatos (sensível a maiúsculas/minúsculas):
   {orgao_list}

4. Regra especial: Apenas leis do tipo "RESOLUÇÃO" podem ter órgão "SEFAZ"

5. Se o tipo de lei requer um "Órgão" mas nenhum é encontrado no texto, leia o texto novamente até encontrá-lo.
6. Não invente ou alucine valores - use apenas o que está explicitamente declarado no texto da lei

Retorne APENAS o valor do órgão como string, ou null se nenhum órgão for necessário ou encontrado. Nenhum texto adicional, sem aspas, sem markdown, sem crases.

Texto da lei:
```
{content}
```

Dados atuais da lei:
{json.dumps(corrected_json, ensure_ascii=False, indent=2)}
"""

