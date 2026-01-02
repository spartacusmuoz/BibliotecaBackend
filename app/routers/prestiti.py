from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime, date
from app.database.models import SessionLocal, Libro, Prestito
from app.database.schemas import BaseModel, PrestitoCreate, PrenotazionePerTitoloRequest
from pydantic import BaseModel
from app.database.session import get_db 
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func 
from app.database.schemas import PrestitoBulkCreate

router = APIRouter(prefix="/prestiti", tags=["Prestiti"])
router = APIRouter(
    prefix="/prestiti",
    tags=["Prestiti"]
)



# POST prestito
@router.post("/")
def registra_prestito(prestito: PrestitoCreate, db: Session = Depends(get_db)):
    db_libro = db.query(Libro).filter(Libro.isbn == prestito.isbn).first()
    if not db_libro or db_libro.copie_disponibili <= 0:
        raise HTTPException(status_code=400, detail="Libro non disponibile")
    
    db_prestito = Prestito(
        id_utente=prestito.id_utente,
        isbn=prestito.isbn,
        data_inizio=datetime.now().date(),
        data_prevista_restituzione=datetime.strptime(prestito.data_prevista_restituzione, "%Y-%m-%d").date(),
        stato="in corso"
    )
    db.add(db_prestito)
    db_libro.copie_disponibili -= 1
    db.commit()
    db.refresh(db_prestito)
    db.refresh(db_libro)
    return db_prestito
# Restituisci un libro





@router.post("/prestiti/bulk")
def crea_prestito_bulk(
    prestito: PrestitoBulkCreate,
    db: Session = Depends(get_db)
):
    prestiti_creati = []

    for libro_info in prestito.libri:
        # Recupera il libro dal DB: prima ISBN, altrimenti titolo
        if libro_info.isbn:
            db_libro = db.query(Libro).filter(Libro.isbn == libro_info.isbn).first()
        elif libro_info.titolo:
            db_libro = db.query(Libro).filter(Libro.titolo == libro_info.titolo).first()
        else:
            raise HTTPException(status_code=400, detail="Devi fornire ISBN o titolo del libro")

        if not db_libro:
            raise HTTPException(
                status_code=404,
                detail=f"Libro non trovato: {libro_info.isbn or libro_info.titolo}"
            )

        # Controllo copie disponibili
        if db_libro.copie_disponibili <= 0:
            raise HTTPException(status_code=400, detail=f"Libro non disponibile: {db_libro.titolo}")

        # Crea il prestito con stato "in corso"
        db_prestito = Prestito(
            id_utente=prestito.id_utente,
            isbn=db_libro.isbn,
            data_inizio=date.today(),
            data_prevista_restituzione=datetime.strptime(
                prestito.data_prevista_restituzione, "%Y-%m-%d"
            ).date(),
            stato="in corso"
        )

        # Decrementa copie disponibili
        db_libro.copie_disponibili -= 1

        # Aggiungi alla sessione
        db.add(db_prestito)
        prestiti_creati.append((db_prestito, db_libro))

    # Commit e refresh dei record
    db.commit()
    for p, l in prestiti_creati:
        db.refresh(p)
        db.refresh(l)

    # Restituisci solo i prestiti creati
    return {
        "numero_prestiti": len(prestiti_creati),
        "prestiti": [
            {
                "id_prestito": p.id_prestito,
                "id_utente": p.id_utente,
                "isbn": p.isbn,
                "data_inizio": p.data_inizio,
                "data_prevista_restituzione": p.data_prevista_restituzione,
                "stato": p.stato
            } for p, _ in prestiti_creati
        ]
    }






@router.post("/prenotazioni/titolo")
def crea_prenotazione_da_titolo(
    payload: PrenotazionePerTitoloRequest,
    db: Session = Depends(get_db)
):
    if not payload.titoli:
        raise HTTPException(400, detail="Nessun libro inserito")

    try:
        for titolo_input in payload.titoli:

            libri = db.query(Libro).filter(
                func.lower(Libro.titolo).like(f"%{titolo_input.lower()}%")
            ).all()

            if len(libri) == 0:
                raise HTTPException(
                    404,
                    detail=f"Nessun libro trovato per '{titolo_input}'"
                )

            if len(libri) > 1:
                raise HTTPException(
                    400,
                    detail=f"Titolo ambiguo '{titolo_input}', specifica meglio"
                )

            libro = libri[0]

            if libro.copie_disponibili <= 0:
                raise HTTPException(
                    400,
                    detail=f"Libro '{libro.titolo}' non disponibile"
                )

            prenotazione = Prestito(
                id_utente=payload.id_utente,
                isbn=libro.isbn,
                data_prenotazione=date.today(),
                data_prevista_restituzione=payload.data_prevista_restituzione,
                stato="PRENOTATO"
            )

            db.add(prenotazione)

        db.commit()
        return {"message": "Prenotazione creata con successo"}

    except Exception as e:
        db.rollback()
        raise e

@router.post("/admin/prenotazioni/{id_prestito}/conferma")
def conferma_prenotazione(
    id_prestito: int,
    db: Session = Depends(get_db)
):
    prestito = db.query(Prestito).get(id_prestito)

    if not prestito or prestito.stato != "PRENOTATO":
        raise HTTPException(400, detail="Prenotazione non valida")

    libro = db.query(Libro).get(prestito.isbn)

    if libro.copie_disponibili <= 0:
        raise HTTPException(400, detail="Libro non più disponibile")

    libro.copie_disponibili -= 1
    prestito.data_inizio = date.today()
    prestito.stato = "IN_CORSO"

    db.commit()
    return {"message": "Prestito avviato"}
    
@router.get("/ritardo")
def prestiti_in_ritardo(db: Session = Depends(get_db)):
    today = date.today()

    prestiti = (
        db.query(Prestito)
        .filter(
            Prestito.data_prevista_restituzione < today,
            Prestito.data_effettiva_restituzione == None,
            Prestito.stato == "in corso"
        )
        .all()
    )

    return [
        {
            "id_prestito": p.id_prestito,
            "id_utente": p.id_utente,
            "isbn": p.isbn,
            "titolo": p.libro.titolo if p.libro else None,
            "data_inizio": p.data_inizio,
            "data_prevista_restituzione": p.data_prevista_restituzione,
            "giorni_ritardo": (today - p.data_prevista_restituzione).days
        }
        for p in prestiti
    ]

@router.get("/prenotazioni")
def lista_prenotazioni(db: Session = Depends(get_db)):
    prenotazioni = (
        db.query(Prestito)
        .filter(Prestito.stato == "PRENOTATO")
        .order_by(Prestito.data_prenotazione.desc())
        .all()
    )

    return [
        {
            "id_prestito": p.id_prestito,
            "id_utente": p.id_utente,
            "isbn": p.isbn,
            "titolo": p.libro.titolo if p.libro else None,
            "autore": p.libro.autore if p.libro else None,
            "data_prenotazione": p.data_prenotazione,
            "data_prevista_restituzione": p.data_prevista_restituzione
        }
        for p in prenotazioni
    ]

