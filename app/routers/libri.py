from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database.models import SessionLocal, Libro
from app.database.schemas import LibroCreate
from app.database.session import get_db 
router = APIRouter(
    prefix="/libri",
    tags=["Libri"]
)



# GET tutti i libri o filtrati
@router.get("/", response_model=List[LibroCreate])
def lista_libri(genere: str = None, autore: str = None, db: Session = Depends(get_db)):
    query = db.query(Libro)
    if genere:
        query = query.filter(Libro.genere == genere)
    if autore:
        query = query.filter(Libro.autore == autore)
    return query.all()

# POST singolo libro
@router.post("/", response_model=LibroCreate)
def aggiungi_libro(libro: LibroCreate, db: Session = Depends(get_db)):
    db_libro = Libro(**libro.dict())
    db.add(db_libro)
    db.commit()
    db.refresh(db_libro)
    return db_libro

# POST bulk libri
@router.post("/bulk")
def crea_libri_bulk(libri: List[LibroCreate], db: Session = Depends(get_db)):
    for libro in libri:
        db_libro = Libro(**libro.dict())
        db.add(db_libro)
    try:
        db.commit()
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
    return {"libri_inseriti": len(libri), "dati": libri}
