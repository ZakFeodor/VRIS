from sqlalchemy import create_engine, func, select
from sqlalchemy.orm import Session

from app.database_logic import Base
from app.models import Habit, User
from app.seed import init_db


def test_database_init():
    """Проверяет безопасное повторное заполнение базы начальными данными.
    """
    test_engine = create_engine("sqlite://")
    Base.metadata.create_all(test_engine)

    with Session(test_engine) as db:
        user = User(
            username="existing_user",
            email="existing@example.com",
            password_hash="existing-hash"
        )
        db.add(user)
        db.commit()
        user_id = user.id

    init_db(test_engine)
    init_db(test_engine)

    with Session(test_engine) as db:
        assert db.get(User, user_id).username == "existing_user"
        assert db.scalar(select(func.count(Habit.id))) == 1

    test_engine.dispose()