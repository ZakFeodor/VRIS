from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database_logic import Base, engine
from app.models import User, Category, Habit, Checkin
from app.security import encode_password

USERS_DATA = [
    ("admin", "admin@gmail.com", "admin123", "admin"),
    ("elena_k", "elena@gmail.com", "user123", "user"),
    ("maxim_dev", "maxim@gmail.com", "user1234", "user"),
]

CATEGORIES_DATA = [
    ("Здоровье", "Вода, режим сна, витамины и общее самочувствие"),
    ("Учеба", "Иностранные языки, конспекты и практика программирования"),
    ("Спорт", "Зарядка, пробежки, растяжка и тренировки"),
    ("Саморазвитие", "Чтение книг, планирование дня, полезные навыки"),
    ("Отдых", "Прогулки, хобби и цифровой детокс перед сном")
]

def init_db(database_engine=engine):
    """Создает таблицы и добавляет отсутствующие начальные данные

    Args:
        database_engine: Движок sqlalchemy для работы с базой данных

    """
    Base.metadata.create_all(database_engine)

    with Session(database_engine) as db:
        users_map = {}
        for username, email, raw_pwd, role in USERS_DATA:
            user = db.scalar(select(User).where(User.username == username))
            if user is None:
                user = User(
                    username=username,
                    email=email,
                    password_hash=encode_password(raw_pwd),
                    role=role
                )
                db.add(user)
                db.flush()
            users_map[username] = user

        cat_map = {}
        for name, desc in CATEGORIES_DATA:
            category = db.scalar(select(Category).where(Category.name == name))
            if category is None:
                category = Category(name=name, description=desc)
                db.add(category)
                db.flush()
            cat_map[name] = category

        sample_habit = db.scalar(
            select(Habit).where(
                Habit.user_id == users_map["elena_k"].id,
                Habit.title == "Пить 2 литра воды"
            )
        )
        if sample_habit is None:
            sample_habit = Habit(
                title="Пить 2 литра воды",
                description="Стакан воды перед едой",
                target_days_per_week=7,
                user_id=users_map["elena_k"].id,
                category_id=cat_map["Здоровье"].id
            )
            db.add(sample_habit)
            db.flush()
            db.add(Checkin(habit_id=sample_habit.id, checkin_date=date.today()))

        db.commit()

if __name__ == "__main__":
    init_db()