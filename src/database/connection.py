"""
Gerenciamento de conexão com o banco de dados Oracle.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.config.settings import DATABASE_URL


def get_db_session():
    """
    Cria e retorna uma sessão do banco de dados Oracle.
    
    Returns:
        Session: Sessão SQLAlchemy configurada para Oracle
        
    Raises:
        ValueError: Se DATABASE_URL não estiver configurada corretamente
    """
    if not DATABASE_URL:
        raise ValueError("DATABASE_URL não está configurada no arquivo .env")
    
    try:
        username, password, host, service_name = DATABASE_URL.split('|')
    except ValueError:
        raise ValueError(
            "DATABASE_URL deve estar no formato: username|password|host|service_name"
        )
    
    # Formata a string de conexão para Oracle
    connection_string = f"oracle+cx_oracle://{username}:{password}@{host}/{service_name}"
    
    engine = create_engine(connection_string)
    Session = sessionmaker(bind=engine)
    return Session()

