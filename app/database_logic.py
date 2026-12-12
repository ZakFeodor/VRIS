from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "habit_tracker.db"

engine = create_engine(
    f"sqlite:///{DB_PATH}",
)

SessionLocal = sessionmaker(bind=engine)


class Base(DeclarativeBase):
    pass


def get_db():
    """Создает сессию базы данных для запроса.

    Args:
        None.

    Returns:
        Генератор, выдающий сессию базы данных и закрывающий ее после запроса.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()