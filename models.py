from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Date, Text, ForeignKey, DateTime, Enum, UniqueConstraint
)
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

class ProgramStudi(Base):
    __tablename__ = "program_studi"
    id = Column(Integer, primary_key=True)
    kode = Column(String(3), unique=True, nullable=False)  # e.g. '001'
    nama = Column(String(255), nullable=False)
    fakultas = Column(String(255), nullable=True)

class CalonMahasiswa(Base):
    __tablename__ = "calon_mahasiswa"
    id = Column(Integer, primary_key=True)
    nama_lengkap = Column(String(255), nullable=False)
    email = Column(String(255), nullable=False, unique=True)
    phone = Column(String(32), nullable=False)
    tanggal_lahir = Column(Date, nullable=True)
    alamat = Column(Text, nullable=True)
    program_studi_id = Column(Integer, ForeignKey("program_studi.id"), nullable=False)
    jalur_masuk = Column(String(50), nullable=True)
    status = Column(Enum("pending", "approved", "rejected", name="status_enum"), default="pending", nullable=False)
    nim = Column(String(32), unique=True, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    approved_at = Column(DateTime, nullable=True)

    program_studi = relationship("ProgramStudi")

class NIMSequence(Base):
    __tablename__ = "nim_sequence"
    id = Column(Integer, primary_key=True)
    year = Column(Integer, nullable=False)
    kode_prodi = Column(String(10), nullable=False)
    last_seq = Column(Integer, nullable=False, default=0)
    __table_args__ = (UniqueConstraint("year", "kode_prodi", name="uq_year_kode"),)