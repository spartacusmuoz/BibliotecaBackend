from pydantic import BaseModel, EmailStr, Field
from datetime import date
from typing import Optional , List
from enum import Enum

class RuoloUtente(str, Enum):
    utente = "utente"
    admin = "admin"
    segretaria = "segretaria"

class LibroCreate(BaseModel):
    copie_disponibili: int
    autore: str
    titolo: str
    genere: str
    isbn: str

    class Config:
        from_attributes = True  # Pydantic V2




# Schema per creare un utente
class UtenteCreate(BaseModel):
   
    nome: str
    cognome: str
    email: str
    password: str  # aggiunto
    data_iscrizione: Optional[date] = None
    ruolo: Optional[RuoloUtente] = RuoloUtente.utente  # default "utente"
    class Config:
        from_attributes = True  # Pydantic v2

# Schema per leggere un utente
class UtenteRead(BaseModel):
    id_utente: int
    tessera_biblioteca: str
    nome: str
    cognome: str
    email: str
    data_iscrizione: date
    ruolo: RuoloUtente 
    class Config:
        from_attributes = True


# Schema per creare prestito
class PrestitoCreate(BaseModel):
    id_utente: int
    isbn: str
    data_prevista_restituzione: str
    
    class Config:
        from_attributes = True  # Pydantic V2   


class PrestitoRead(BaseModel):
    id_prestito: int
    id_utente: int
    isbn: str
    data_inizio: date
    data_prevista_restituzione: date
    data_effettiva_restituzione: Optional[date]
    stato: str

    class Config:
        from_attributes = True




class PrestitoLibro(BaseModel):
    isbn: Optional[str] = Field(default=None, example=None, description="Inserisci ISBN se disponibile")
    titolo: Optional[str] = Field(default=None, example="Harry Potter and the Prisoner of Azkaban")


class PrestitoBulkCreate(BaseModel):
    id_utente: int
    libri: List[PrestitoLibro]  # lista di libri da prestare
    data_prevista_restituzione: str  # formato "YYYY-MM-DD"

class UserLogin(BaseModel):
    username: str
    password: str

class UserRegister(BaseModel):
    username: EmailStr
    password: str
    nome: str
    cognome: str



class UserBulkDelete(BaseModel):
    emails: List[EmailStr]



class UtentePatch(BaseModel):
    nome: Optional[str] = None
    cognome: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None  # se vuoi permettere cambio password
    ruolo: RuoloUtente 



class PrenotazionePerTitoloRequest(BaseModel):
    id_utente: int
    titoli: List[str]   # 👈 nomi dei libri
    data_prevista_restituzione: date


class LibroStorico(BaseModel):
    titolo: str
    autore: str

class PrestitoStoricoResponse(BaseModel):
    id_prestito: int
    stato: str
    data_prenotazione: Optional[date]
    data_prevista_restituzione: date
    data_effettiva_restituzione: Optional[date]
    libro: LibroStorico
    

class StoricoUtenteResponse(BaseModel):
    id_utente: int
    prestiti: List[PrestitoStoricoResponse]
    ruolo: RuoloUtente