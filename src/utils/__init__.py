"""
Módulo de utilitários.
"""

from .sql_generator import get_sql_upsert_cmd
from .json_parser import parse_json_to_law, parse_all_json_files

__all__ = [
    'get_sql_upsert_cmd',
    'parse_json_to_law',
    'parse_all_json_files'
]

