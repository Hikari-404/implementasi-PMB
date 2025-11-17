from sqlalchemy.orm import Session
from sqlalchemy import select, update
from datetime import datetime
from models import CalonMahasiswa, ProgramStudi, NIMSequence

def create_calon(db: Session, payload):
    # check duplicate email
    existing = db.execute(select(CalonMahasiswa).where(CalonMahasiswa.email == payload.email)).scalar_one_or_none()
    if existing:
        raise ValueError("Email already registered")
    # resolve program studi
    program = db.execute(select(ProgramStudi).where(ProgramStudi.kode == payload.program_studi_kode)).scalar_one_or_none()
    if not program:
        raise ValueError("Program studi tidak ditemukan")
    calon = CalonMahasiswa(
        nama_lengkap=payload.nama_lengkap,
        email=payload.email,
        phone=payload.phone,
        tanggal_lahir=payload.tanggal_lahir,
        alamat=payload.alamat,
        program_studi_id=program.id,
        jalur_masuk=payload.jalur_masuk,
        status="pending",
    )
    db.add(calon)
    db.commit()
    db.refresh(calon)
    return calon

def get_calon(db: Session, calon_id: int):
    return db.execute(select(CalonMahasiswa).where(CalonMahasiswa.id == calon_id)).scalar_one_or_none()

def generate_nim(db: Session, tahun: int, kode_prodi: str) -> str:
    # IMPORTANT: This must be called inside a DB transaction.
    # Use SELECT ... FOR UPDATE on nim_sequence row for (tahun, kode_prodi)
    seq_row = db.execute(
        select(NIMSequence).where(NIMSequence.year == tahun, NIMSequence.kode_prodi == kode_prodi).with_for_update()
    ).scalar_one_or_none()
    if seq_row is None:
        seq_row = NIMSequence(year=tahun, kode_prodi=kode_prodi, last_seq=1)
        db.add(seq_row)
        seq = 1
    else:
        seq_row.last_seq += 1
        seq = seq_row.last_seq
    # flush so that row is updated before commit
    db.flush()
    nim = f"{tahun}{kode_prodi}{seq:04d}"
    return nim

def approve_calon(db: Session, calon: CalonMahasiswa):
    # idempotent: if already approved, return nim
    if calon.status == "approved":
        return {"id": calon.id, "nim": calon.nim, "status": calon.status}
    # Begin transaction block
    try:
        # Start transaction by using db.begin() or ensure session is in transaction
        tahun = datetime.utcnow().year
        kode_prodi = calon.program_studi.kode
        nim = generate_nim(db, tahun, kode_prodi)
        calon.nim = nim
        calon.status = "approved"
        calon.approved_at = datetime.utcnow()
        db.commit()
        db.refresh(calon)
        return {"id": calon.id, "nim": calon.nim, "status": calon.status}
    except Exception:
        db.rollback()
        raise
