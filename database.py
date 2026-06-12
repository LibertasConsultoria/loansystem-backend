from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from dotenv import load_dotenv
import os

load_dotenv()


# ================== CONFIGURAÇÃO DO BANCO ==================
# ALTERE AQUI com seus dados reais do PostgreSQL
DATABASE_URL = os.getenv("DATABASE_URL")

# Solução para erro de encoding (importante no Windows)
engine = create_engine(
    DATABASE_URL, 
    echo=False,
    pool_pre_ping=True  # ajuda com conexões instáveis
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()