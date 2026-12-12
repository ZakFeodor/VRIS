from datetime import date
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database_logic import get_db
from app.models import Habit, Checkin, User
from app.dependencies import get_user_habit, get_current_user
from app.services.streaks import calculate_streak

router = APIRouter(prefix="/api")

@router.post("/habits/{habit_id}/toggle-today")
def toggle_habit_today(
    habit: Habit = Depends(get_user_habit),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Переключает отметку привычки за сегодня и обновляет сводные данные.

    Args:
        habit: Привычка текущего пользователя.
        user: Текущий пользователь.
        db: Сессия базы данных.

    Returns:
        Словарь с состоянием отметки, серией и дневной статистикой.
    """
    today = date.today()
    checkin_stmt = select(Checkin).where(Checkin.habit_id == habit.id, Checkin.checkin_date == today)
    existing_checkin = db.scalar(checkin_stmt)

    if existing_checkin:
        db.delete(existing_checkin)
        done_today = False
    else:
        new_checkin = Checkin(habit_id=habit.id, checkin_date=today)
        db.add(new_checkin)
        done_today = True

    db.commit()
    checkin_dates = db.scalars(
        select(Checkin.checkin_date).where(Checkin.habit_id == habit.id)
    ).all()
    streak = calculate_streak(checkin_dates, today=today)

    all_user_habits_stmt = select(Habit.id).where(Habit.user_id == user.id)
    user_habit_ids = db.scalars(all_user_habits_stmt).all()

    completed_today_stmt = select(Checkin).where(
        Checkin.habit_id.in_(user_habit_ids),
        Checkin.checkin_date == today
    )
    completed_today_count = len(db.scalars(completed_today_stmt).all())

    return {
        "success": True,
        "done_today": done_today,
        "streak": streak,
        "completed_today_count": completed_today_count,
        "total_habits": len(user_habit_ids)
    }