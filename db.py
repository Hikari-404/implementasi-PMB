from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Database configuration - sesuaikan dengan database Anda
# Menggunakan SQLite untuk development/testing
DATABASE_URL = "sqlite:///./pmb_db.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
