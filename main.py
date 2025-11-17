from fastapi import FastAPI, Depends, HTTPException, status
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy.orm import Session
from datetime import datetime
import re

from models import Base, CalonMahasiswa, ProgramStudi, NIMSequence
from db import SessionLocal, engine  # assume db.py sets engine and SessionLocal
from crud import create_calon, approve_calon, get_calon

app = FastAPI()

# Pydantic schemas
phone_regex = r"^(?:\+62|62|0)8[1-9]\d{6,9}$"  # contoh pattern Indonesia

class RegisterIn(BaseModel):
    nama_lengkap: str
    email: EmailStr
    phone: str = Field(..., pattern=phone_regex)
    tanggal_lahir: str | None
    alamat: str | None
    program_studi_kode: str
    jalur_masuk: str | None

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterIn, db: Session = Depends(get_db)):
    try:
        calon = create_calon(db, payload)
        return {"id": calon.id, "status": calon.status}
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))

@app.put("/approve/{calon_id}")
def approve(calon_id: int, db: Session = Depends(get_db)):
    calon = get_calon(db, calon_id)
    if not calon:
        raise HTTPException(status_code=404, detail="Calon tidak ditemukan")
    result = approve_calon(db, calon)
    return result

@app.get("/status/{calon_id}")
def status(calon_id: int, db: Session = Depends(get_db)):
    calon = get_calon(db, calon_id)
    if not calon:
        raise HTTPException(status_code=404, detail="Calon tidak ditemukan")
    return {
        "id": calon.id,
        "status": calon.status,
        "nim": calon.nim
    }