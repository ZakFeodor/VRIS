from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import RedirectResponse

from exceptions import NotAuthenticatedError, ForbiddenError
from app.routers import auth, habits, api, admin
from app.seed import init_db
from app.templates import templates

app = FastAPI()
BASE_DIR = Path(__file__).resolve().parent.parent

init_db()

app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

@app.exception_handler(NotAuthenticatedError)
def not_authenticated_handler(request: Request, exc: NotAuthenticatedError):
    """Перенаправляет неавторизованного пользователя на страницу входа

    Args:
        request: Текущий HTTP запрос
        exc: Ошибка отсутствующей авторизации

    Returns:
        Перенаправление на страницу входа
    """
    return RedirectResponse(url="/login?msg=auth_required", status_code=303)

@app.exception_handler(ForbiddenError)
def forbidden_handler(request: Request, exc: ForbiddenError):
    """Показывает страницу отказа в доступе

    Args:
        request: Текущий HTTP запрос
        exc: Ошибка запрета доступа

    Returns:
        HTML ответ со страницей ошибки 403
    """
    return templates.TemplateResponse(
        name="errors/403.html",
        context={"request": request, "error": exc.message},
        status_code=403
    )

app.include_router(auth.router)
app.include_router(habits.router)
app.include_router(api.router)
app.include_router(admin.router)

@app.get("/")
def root():
    """Перенаправляет с главной страницы на регистрацию

    Returns:
        Перенаправление на страницу регистрации
    """
    return RedirectResponse(url="/register", status_code=303)