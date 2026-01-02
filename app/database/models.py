# models.py
from sqlalchemy import create_engine, Column, Integer, String, Date, ForeignKey, Text
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from datetime import date
# Creazione della base per i modelli SQLAlchemy
Base = declarative_base()

class Libro(Base):
    __tablename__ = 'libri'
    isbn = Column(String, primary_key=True, index=True)
    titolo = Column(String(500))
    autore = Column(String(200))
    genere = Column(String(100))
    copie_disponibili = Column(Integer)

class Utente(Base):
    __tablename__ = 'utenti'
    id_utente = Column(Integer, primary_key=True, index=True)
    tessera_biblioteca = Column(String, unique=True)
    nome = Column(String)
    cognome = Column(String)
    email = Column(String)
    password = Column(String)  # aggiunto
    data_iscrizione = Column(Date)
    ruolo = Column(String)  # ruolo: utente, segretaria, admi
class Prestito(Base):
    __tablename__ = 'prestiti'
    id_prestito = Column(Integer, primary_key=True, index=True)
    id_utente = Column(Integer, ForeignKey('utenti.id_utente'))
    isbn = Column(String, ForeignKey('libri.isbn'))
    data_inizio = Column(Date)
    data_prevista_restituzione = Column(Date)
    data_effettiva_restituzione = Column(Date, nullable=True)
    stato = Column(String)  # In corso, restituito, in ritardo
    data_prenotazione = Column(Date, default=date.today)  # 👈 DEVE ESSERCI
    # Relazioni con Utente e Libro
    utente = relationship("Utente", back_populates="prestiti")
    libro = relationship("Libro", back_populates="prestiti")

Utente.prestiti = relationship("Prestito", back_populates="utente")
Libro.prestiti = relationship("Prestito", back_populates="libro")

# Creazione del database SQLite
DATABASE_URL = "sqlite:///./biblioteca.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Funzione per creare le tabelle
def create_db():
    Base.metadata.create_all(bind=engine)

