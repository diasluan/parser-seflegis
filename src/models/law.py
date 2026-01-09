"""
Modelo de dados para representar uma Lei/Norma Jurídica.
"""

from sqlalchemy import Column, String, Date, Integer
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Law(Base):
    """Modelo SQLAlchemy para a tabela de normas jurídicas."""
    
    __tablename__ = 'SEFLEGIS.NORMA_NORMAJURIDICA'

    id = Column(Integer, primary_key=True)
    tipo_id = Column(Integer)
    numero = Column(String)
    ano = Column(Integer)
    data = Column(Date)
    esfera_federacao = Column(String)
    data_publicacao = Column(Date)
    veiculo_publicacao = Column(String)
    ementa = Column(String)
    indexacao = Column(String)
    pagina_inicio_publicacao = Column(String)
    orgao_id = Column(Integer)

    def get_sql_cmd(self):
        """
        Gera comando SQL MERGE para inserir ou atualizar a lei no banco de dados.
        
        Returns:
            str: Comando SQL MERGE formatado
        """
        orgao_value = f"{self.orgao_id}" if self.orgao_id is not None else "NULL"
        return f"""MERGE INTO SEFLEGIS.NORMA_NORMAJURIDICA t USING ( SELECT {self.tipo_id} AS tipo_id, '{self.numero}' AS numero, {self.ano} AS ano, TO_DATE('{self.data}', 'YYYY-MM-DD HH24:MI:SS') AS data, '{self.esfera_federacao}' AS esfera_federacao, TO_DATE('{self.data_publicacao}', 'YYYY-MM-DD HH24:MI:SS') AS data_publicacao, '{self.veiculo_publicacao}' AS veiculo_publicacao, '{self.ementa}' AS ementa, '{self.indexacao}' AS indexacao, '{self.pagina_inicio_publicacao}' AS pagina_inicio_publicacao, {orgao_value} AS orgao_id FROM dual ) s ON (t.numero = s.numero AND t.tipo_id = s.tipo_id AND t.data = s.data) WHEN MATCHED THEN UPDATE SET t.ano = s.ano, t.esfera_federacao = s.esfera_federacao, t.data_publicacao = s.data_publicacao, t.veiculo_publicacao = s.veiculo_publicacao, t.ementa = s.ementa, t.indexacao = s.indexacao, t.pagina_inicio_publicacao = s.pagina_inicio_publicacao, t.orgao_id = s.orgao_id WHEN NOT MATCHED THEN INSERT (tipo_id, numero, ano, data, esfera_federacao, data_publicacao, veiculo_publicacao, ementa, indexacao, pagina_inicio_publicacao, orgao_id) VALUES (s.tipo_id, s.numero, s.ano, s.data, s.esfera_federacao, s.data_publicacao, s.veiculo_publicacao, s.ementa, s.indexacao, s.pagina_inicio_publicacao, s.orgao_id);"""

    def __repr__(self):
        return f"<Law(tipo_id={self.tipo_id}, numero={self.numero}, ano={self.ano})>"

