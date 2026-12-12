from datetime import datetime
from fastapi import Request, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database_logic import get_db
from app.models import Session as UserSession, User, Habit
from exceptions import NotAuthenticatedError, ForbiddenError

def get_current_user(request: Request, db: Session = Depends(get_db)) -> User:
    """Находит пользователя по идентификатору сессии из cookie

    Args:
        request: Текущий HTTP запрос
        db: Сессия базы данных

    Returns:
        Пользователя, связанного с действующей сессией
    """
    session_id = request.cookies.get("session_id")
    if not session_id:
        raise NotAuthenticatedError()

    stmt = select(UserSession).where(UserSession.id == session_id)
    db_session = db.scalar(stmt)

    if not db_session:
        raise NotAuthenticatedError()
    if db_session.expires_at < datetime.now():
        db.delete(db_session)
        db.commit()
        raise NotAuthenticatedError()

    return db_session.user

def require_admin(user: User = Depends(get_current_user)) -> User:
    """Проверяет, что пользователь имеет права администратора

    Args:
        user: Текущий пользователь

    Returns:
        Проверенного пользователя администратора
    """
    if user.role != "admin":
        raise ForbiddenError("Требуются права администратора")
    return user

def get_user_habit(habit_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)) -> Habit:
    """Находит привычку и проверяет, что она принадлежит пользователю

    Args:
        habit_id: Идентификатор привычки
        user: Текущий пользователь
        db: Сессия базы данных

    Returns:
        Привычку, доступную текущему пользователю
    """
    stmt = select(Habit).where(Habit.id == habit_id)
    habit = db.scalar(stmt)
    if not habit:
        raise ForbiddenError("Привычка не найдена")
    if habit.user_id != user.id:
        raise ForbiddenError("У вас нет доступа к этой привычке")
    return habit