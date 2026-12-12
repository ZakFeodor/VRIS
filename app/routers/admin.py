from fastapi import APIRouter, Request, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database_logic import get_db
from app.models import User
from app.dependencies import require_admin
from app.templates import templates

router = APIRouter(prefix="/admin")

@router.get("/users")
def get_all_users(
    request: Request,
    current_admin: User = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Показывает администратору список пользователей.

    Args:
        request: Текущий HTTP-запрос.
        current_admin: Пользователь с правами администратора.
        db: Сессия базы данных.

    Returns:
        HTML ответ со списком пользователей.
    """
    users = db.scalars(select(User).order_by(User.id)).all()
    return templates.TemplateResponse(
        request=request,
        name="admin/users.html",
        context={"users": users, "user": current_admin}
    )