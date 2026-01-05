from app.core.database import get_db
from sqlalchemy.orm import Session
from typing import Generator

# Dependency para sessão do banco de dados
# Simplesmente re-exportamos o get_db que já gerencia o ciclo de vida corretamente
get_database = get_db
