"""
Módulo de serviços de IA.
"""

from .service import AIService
from .prompts import (
    get_extraction_prompt,
    get_correction_prompt,
    get_orgao_determination_prompt
)

__all__ = [
    'AIService',
    'get_extraction_prompt',
    'get_correction_prompt',
    'get_orgao_determination_prompt'
]

