from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

DATABASE_URL = os.getenv("DATABASE_URL", "mysql+pymysql://fooduser:foodpass123@localhost:3306/fooddb")

engine = create_engine(
    DATABASE_URL,
    echo=True,               # keep true for now
    pool_pre_ping=True       # avoids stale DB connections
)

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False
)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
