# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Importa tutti i router dal modulo routers
from app.routers import libri, prestiti, utenti, login

# ------------------------------
# APP FastAPI
# ------------------------------
app = FastAPI(title="Biblioteca API")

# ------------------------------
# CORS (frontend su porta 9000)
# ------------------------------
origins = [
    "http://localhost:9001",
    "http://127.0.0.1:9001",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ------------------------------
# Include routers
# ------------------------------
app.include_router(libri.router)
app.include_router(prestiti.router)
app.include_router(utenti.router)
app.include_router(login.router)

@app.get("/")
def root():
    return {"status": "Backend Biblioteca OK 🚀"}






