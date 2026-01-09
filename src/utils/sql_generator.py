"""
Utilitários para geração de comandos SQL.
"""

from src.models.law import Law


def get_sql_upsert_cmd(law_obj: Law, table_name: str = "seflegis.norma_normajuridica") -> str:
    """
    Gera um comando SQL UPSERT (MERGE) para a lei fornecida.
    
    Args:
        law_obj: Objeto Law a ser inserido/atualizado
        table_name: Nome da tabela (padrão: seflegis.norma_normajuridica)
        
    Returns:
        str: Comando SQL MERGE formatado
    """
    def sql_val(val):
        """Formata valor para SQL."""
        if val is None:
            return "NULL"
        if isinstance(val, str):
            return "'" + val.replace("'", "''") + "'"
        if isinstance(val, bool):
            return '1' if val else '0'
        return str(val)
    
    # Unique keys for matching
    keys = ['tipo_id', 'numero', 'ano', 'orgao_id']
    
    # All fields to update/insert
    fields = [
        'tipo_id',
        'numero',
        'ano',
        'data',
        'esfera_federacao',
        'data_publicacao',
        'veiculo_publicacao',
        'ementa',
        'indexacao',
        'pagina_inicio_publicacao',
        'orgao_id'
    ]
    
    # Build the SQL
    merge_sql = f"MERGE INTO {table_name} t\n"
    merge_sql += "USING (SELECT\n"
    merge_sql += ",\n".join([
        f"{sql_val(getattr(law_obj, f))} AS {f}" for f in fields
    ])
    merge_sql += "\nFROM dual) s\n"
    merge_sql += "ON (\n"
    merge_sql += " AND ".join([f"t.{k} = s.{k}" for k in keys])
    merge_sql += ")\n"
    merge_sql += "WHEN MATCHED THEN\n"
    merge_sql += "  UPDATE SET\n"
    merge_sql += ",\n".join([
        f"t.{f} = s.{f}" for f in fields if f not in keys
    ])
    merge_sql += "\nWHEN NOT MATCHED THEN\n"
    merge_sql += f"  INSERT ({', '.join(fields)})\n"
    merge_sql += f"  VALUES ({', '.join(['s.' + f for f in fields])});"
    
    return merge_sql.replace("'None'", "NULL")

