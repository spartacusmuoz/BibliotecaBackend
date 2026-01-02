from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from datetime import date
import uuid
from app.database.models import SessionLocal, Utente,  Prestito
from app.database.schemas import UtenteCreate, UtenteRead, UserBulkDelete, UtentePatch, StoricoUtenteResponse
from app.database.session import get_db 
from sqlalchemy import delete
from passlib.context import CryptContext


# Definizione globale (all’inizio del file)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

router = APIRouter(
    prefix="/utenti",
    tags=["utenti"]
)






# -----------------------------
# POST: crea un nuovo utente
# -----------------------------










# -----------------------------
# Singolo utente
# -----------------------------
@router.post("/", response_model=UtenteRead)
def crea_utente(utente: UtenteCreate, db: Session = Depends(get_db)):
    tessera = str(uuid.uuid4())[:10]

    nuovo_utente = Utente(
        nome=utente.nome,
        cognome=utente.cognome,
        email=utente.email,
        tessera_biblioteca=tessera,
        data_iscrizione=date.today()
    )

    db.add(nuovo_utente)
    db.commit()
    db.refresh(nuovo_utente)
    return nuovo_utente

# -----------------------------
# Inserimento bulk (più utenti)
# -----------------------------
@router.post("/bulk", response_model=List[UtenteRead])
def crea_utenti_bulk(utenti: List[UtenteCreate], db: Session = Depends(get_db)):
    nuovi_utenti = []

    for utente in utenti:
        # controllo duplicato (consigliato)
        esiste = db.query(Utente).filter(Utente.email == utente.email).first()
        if esiste:
            continue  # oppure raise HTTPException

        hashed_password = pwd_context.hash(utente.password[:72])

        nuovo_utente = Utente(
            nome=utente.nome,
            cognome=utente.cognome,
            email=utente.email,
            tessera_biblioteca=str(uuid.uuid4())[:10],
            data_iscrizione=utente.data_iscrizione or date.today(),
            password=hashed_password,  # ✅ ORA È CORRETTA
            ruolo=utente.ruolo.value if utente.ruolo else "utente"  # ✅ assegna ruolo
        )

        nuovi_utenti.append(nuovo_utente)

    db.add_all(nuovi_utenti)
    db.commit()

    for u in nuovi_utenti:
        db.refresh(u)

    return nuovi_utenti


# -----------------------------
# GET: recupera tutti gli utenti
# -----------------------------
@router.get("/", response_model=List[UtenteRead])
def leggi_utenti(db: Session = Depends(get_db)):
    return db.query(Utente).all()





@router.delete("/users/bulk-delete")
def bulk_delete_users(
    payload: UserBulkDelete,
    db: Session = Depends(get_db)
):
    if not payload.emails:
        raise HTTPException(status_code=400, detail="Lista email vuota")

    result = (
        db.query(Utente)
        .filter(Utente.email.in_(payload.emails))
        .delete(synchronize_session=False)
    )

    db.commit()

    if result == 0:
        raise HTTPException(status_code=404, detail="Nessun utente trovato")

    return {
        "utenti_eliminati": result
    }


@router.patch("/utenti/{utente_id}", response_model=UtenteRead)
def aggiorna_parziale_utente(
    utente_id: int,
    update: UtentePatch,
    db: Session = Depends(get_db)
):
    utente = db.query(Utente).filter(Utente.id_utente == utente_id).first()
    if not utente:
        raise HTTPException(status_code=404, detail="Utente non trovato")
    
    # Aggiorna solo i campi forniti
    if update.nome is not None:
        utente.nome = update.nome
    if update.cognome is not None:
        utente.cognome = update.cognome
    if update.email is not None:
        # Controllo duplicato
        esiste = db.query(Utente).filter(Utente.email == update.email, Utente.id_utente != utente_id).first()
        if esiste:
            raise HTTPException(status_code=400, detail="Email già in uso")
        utente.email = update.email
    if update.password is not None:
        utente.password = pwd_context.hash(update.password[:72])  # hash della nuova password

    db.commit()
    db.refresh(utente)
    
    return utente


@router.get("/utenti/{id_utente}/storico", response_model=StoricoUtenteResponse)
def storico_utente(id_utente: int, db: Session = Depends(get_db)):

    utente = db.query(Utente).filter(Utente.id_utente == id_utente).first()
    if not utente:
        raise HTTPException(status_code=404, detail="Utente non trovato")

    prestiti = (
        db.query(Prestito)
        .filter(Prestito.id_utente == id_utente)
        .order_by(Prestito.data_prenotazione.desc())
        .all()
    )

    return {
        "id_utente": utente.id_utente,
        "ruolo": utente.ruolo,
        "prestiti": [
            {
                "id_prestito": p.id_prestito,
                "stato": p.stato,
                "data_prenotazione": p.data_prenotazione,
                "data_prevista_restituzione": p.data_prevista_restituzione,
                "data_effettiva_restituzione": p.data_effettiva_restituzione,
                "libro": {
                    "titolo": p.libro.titolo if p.libro else None,
                    "autore": p.libro.autore if p.libro else None
                }
            }
            for p in prestiti
        ]
    }
