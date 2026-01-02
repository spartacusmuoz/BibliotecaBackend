from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

# URL del database
DATABASE_URL = "sqlite:///./biblioteca.db"

# Creazione engine SQLAlchemy
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

# Creazione della sessione
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Funzione per ottenere la sessione nel contesto di FastAPI
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
