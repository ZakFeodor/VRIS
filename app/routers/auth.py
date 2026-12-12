from datetime import datetime, timedelta
import secrets
from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError
from sqlalchemy import select, or_
from sqlalchemy.orm import Session

from app.database_logic import get_db
from app.models import User, Session as UserSession
from app.schemas import RegisterForm
from app.security import encode_password, verify_password
from app.templates import templates

router = APIRouter()
SESSION_LIFETIME_DAYS = 7

notify_dict = {
    "registered": "Регистрация прошла успешно! Войдите в аккаунт.",
    "auth_required": "Для доступа к этой странице необходимо войти.",
    "logged_out": "Вы успешно вышли из системы."
}

@router.get("/register", response_class=HTMLResponse)
def get_register(request: Request):
    """Показывает форму регистрации.

    Args:
        request: Текущий HTTP-запрос.

    Returns:
        HTML ответ с формой регистрации.
    """
    return templates.TemplateResponse(request=request, name="register.html", context={})

@router.post("/register")
def post_register(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_db)
):
    """Проверяет данные и регистрирует нового пользователя.

    Args:
        request: Текущий HTTP запрос.
        username: Имя нового пользователя.
        email: Адрес электронной почты.
        password: Пароль нового пользователя.
        session: Сессия базы данных.

    Returns:
        Страницу с ошибкой или перенаправление на вход.
    """
    try:
        form_data = RegisterForm(username=username, email=email, password=password)
    except ValidationError as e:
        error_msg = e.errors()[0]["msg"]
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": error_msg},
            status_code=400
        )

    exists = session.scalar(
        select(User)
        .where(or_(User.username == form_data.username, User.email == form_data.email))
    )
    if exists:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": "Пользователь с таким логином или email уже существует"},
            status_code=400
        )

    new_user = User(
        username=form_data.username,
        email=form_data.email,
        password_hash=encode_password(form_data.password),
        role="user"
    )
    session.add(new_user)
    session.commit()
    return RedirectResponse("/login?msg=registered", status_code=303)

@router.get("/login", response_class=HTMLResponse)
def get_login(request: Request, msg: str | None = None):
    """Показывает форму входа и сообщение о результате операции.

    Args:
        request: Текущий HTTP запрос.
        msg: Необязательный ключ сообщения для страницы входа

    Returns:
        HTML ответ с формой входа и сообщением.
    """
    success = notify_dict.get(msg) if msg != "auth_required" else None
    error = notify_dict.get(msg) if msg == "auth_required" else None
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"success": success, "error": error}
    )

@router.post("/login")
def post_login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    session: Session = Depends(get_db)
):
    """Проверяет учетные данные и создает сессию пользователя

    Args:
        request: Текущий HTTP запрос.
        username: Имя пользователя для входа.
        password: Пароль пользователя.
        session: Сессия базы данных

    Returns:
        Страницу с ошибкой или перенаправление к привычкам.
    """
    user = session.scalar(select(User).where(User.username == username))
    if not user or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": "Неверный логин или пароль"},
            status_code=400
        )

    if not user.password_hash.startswith("pbkdf2_sha256$"):
        user.password_hash = encode_password(password)

    session_id = secrets.token_urlsafe(32)
    expires_at = datetime.now() + timedelta(days=SESSION_LIFETIME_DAYS)

    db_session = UserSession(id=session_id, user_id=user.id, expires_at=expires_at)
    session.add(db_session)
    session.commit()

    response = RedirectResponse(url="/main_page/habits", status_code=303)
    response.set_cookie(
        key="session_id",
        value=session_id,
        max_age=SESSION_LIFETIME_DAYS * 86400,
        httponly=True,
        samesite="lax"
    )
    return response

@router.post("/logout")
def logout(request: Request, session: Session = Depends(get_db)):
    """Завершает текущую сессию и удаляет cookie авторизации.

    Args:
        request: Текущий HTTP запрос
        session: Сессия базы данных.

    Returns:
        Перенаправление на страницу входа.
    """
    session_id = request.cookies.get("session_id")
    if session_id:
        db_sess = session.scalar(select(UserSession).where(UserSession.id == session_id))
        if db_sess:
            session.delete(db_sess)
            session.commit()

    response = RedirectResponse(url="/login?msg=logged_out", status_code=303)
    response.delete_cookie("session_id", samesite="lax")
    return response