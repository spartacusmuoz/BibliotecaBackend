from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from app.database.models import Utente, SessionLocal
from app.database.schemas import UserLogin, UserRegister
from app.database.session import get_db
from datetime import date
import uuid

router = APIRouter(prefix="/login", tags=["Login"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")




@router.post("/")
def login(user: UserLogin, db: Session = Depends(get_db)):
    utente = db.query(Utente).filter(Utente.email == user.username).first()
    if utente and pwd_context.verify(user.password[:72], utente.password):
        return {"id_utente": utente.id_utente,"username": utente.email,
        "ruolo": utente.ruolo}
    raise HTTPException(status_code=400, detail="Username o password errati")





@router.post("/register")
def register(user: UserRegister, db: Session = Depends(get_db)):
    # controlla se esiste già
    esiste = db.query(Utente).filter(Utente.email == user.username).first()
    if esiste:
        raise HTTPException(status_code=400, detail="Utente già esistente")
    hashed_password = pwd_context.hash(user.password[:72])
    nuovo_utente = Utente(
        nome=user.nome,
        cognome=user.cognome,
        email=user.username,  # email = username
        tessera_biblioteca=str(uuid.uuid4())[:10],
        data_iscrizione=date.today(),
        password=pwd_context.hash(user.password)  # aggiungi campo password nel modello Utente
    )

    db.add(nuovo_utente)
    db.commit()
    db.refresh(nuovo_utente)
    return {"id_utente": nuovo_utente.id_utente}
