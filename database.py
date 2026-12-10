import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./piazza.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    # creates session object when http request arrives
    db = SessionLocal()
    try:
        # provide the session to endpoint
        yield db
    finally:
        # release database resources
        # after enpoint performed db op
        db.close()
