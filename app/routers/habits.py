from datetime import date
from typing import Optional

from fastapi import APIRouter, Request, Depends, Form, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.templates import templates
from app.database_logic import get_db
from app.models import User, Habit, Category
from app.schemas import HabitForm
from app.services.csv_import import parse_habits_csv
from app.dependencies import get_current_user, get_user_habit
from app.services.streaks import calculate_streak, get_recent_days_status

router = APIRouter(prefix="/main_page/habits")


@router.get("", response_class=HTMLResponse)
def get_habits(
    request: Request,
    category_id: Optional[int] = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Показывает список привычек пользователя с текущей статистикой

    Args:
        request: Текущий HTTP запрос
        category_id: Необязательный идентификатор категории для фильтра
        db: Сессия базы данных
        user: Текущий пользователь

    Returns:
        HTML ответ со списком привычек и статистикой
    """
    query = select(Habit).where(Habit.user_id == user.id)
    if category_id:
        query = query.where(Habit.category_id == category_id)

    habits = db.scalars(query).all()
    categories = db.scalars(select(Category)).all()

    today = date.today()
    habits_data = []
    completed_today_count = 0
    best_streak = 0

    for habit in habits:
        checkin_dates = [c.checkin_date for c in habit.checkins]
        streak = calculate_streak(checkin_dates, today=today)
        is_done_today = today in set(checkin_dates)

        if is_done_today:
            completed_today_count += 1
        if streak > best_streak:
            best_streak = streak

        habits_data.append({
            "habit": habit,
            "streak": streak,
            "is_done_today": is_done_today
        })

    return templates.TemplateResponse(
        request=request,
        name="habits/list.html",
        context={
            "user": user,
            "habits_data": habits_data,
            "categories": categories,
            "selected_category": category_id,
            "total_habits": len(habits),
            "completed_today_count": completed_today_count,
            "best_streak": best_streak
        }
    )


@router.get("/new", response_class=HTMLResponse)
def get_new_habit(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Показывает форму создания привычки

    Args:
        request: Текущий HTTP-запрос
        db: Сессия базы данных
        user: Текущий пользователь

    Returns:
        HTML ответ с пустой формой и доступными категориями
    """
    categories = db.scalars(select(Category)).all()
    return templates.TemplateResponse(
        request=request,
        name="habits/form.html",
        context={
            "user": user,
            "categories": categories,
            "habit": None
        }
    )


@router.post("/new")
def post_new_habit(
    request: Request,
    title: str = Form(...),
    category_id: int = Form(...),
    target_days_per_week: int = Form(...),
    description: str = Form(""),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Проверяет данные формы и создает привычку

    Args:
        request: Текущий HTTP запрос
        title: Название привычки
        category_id: Идентификатор выбранной категории
        target_days_per_week: Целевое число дней в неделю
        description: Описание привычки
        db: Сессия базы данных
        user: Текущий пользователь

    Returns:
        HTML ответ с ошибкой или перенаправление к списку привычек
    """
    categories = db.scalars(select(Category)).all()

    try:
        form_data = HabitForm(
            title=title,
            category_id=category_id,
            target_days_per_week=target_days_per_week,
            description=description
        )
    except ValidationError as e:
        return templates.TemplateResponse(
            request=request,
            name="habits/form.html",
            context={
                "user": user,
                "categories": categories,
                "habit": None,
                "error": e.errors()[0]["msg"]
            },
            status_code=400
        )

    category = db.get(Category, form_data.category_id)
    if not category:
        return templates.TemplateResponse(
            request=request,
            name="habits/form.html",
            context={
                "user": user,
                "categories": categories,
                "habit": None,
                "error": "Выбранная категория не существует"
            },
            status_code=400
        )

    new_habit = Habit(
        title=form_data.title,
        category_id=form_data.category_id,
        target_days_per_week=form_data.target_days_per_week,
        description=form_data.description,
        user_id=user.id
    )
    db.add(new_habit)
    db.commit()

    return RedirectResponse(url="/main_page/habits", status_code=303)


@router.get("/{habit_id:int}", response_class=HTMLResponse)
def get_habit_detail(
    request: Request,
    habit: Habit = Depends(get_user_habit),
    user: User = Depends(get_current_user)
):
    """Показывает сведения о привычке и ее отметках

    Args:
        request: Текущий HTTP-запрос
        habit: Привычка текущего пользователя
        user: Текущий пользователь

    Returns:
        HTML ответ с подробностями привычки
    """
    checkin_dates = [c.checkin_date for c in habit.checkins]
    today = date.today()
    streak = calculate_streak(checkin_dates, today=today)
    week_status = get_recent_days_status(checkin_dates, days=7, today=today)

    sorted_checkins = sorted(habit.checkins, key=lambda c: c.checkin_date, reverse=True)

    return templates.TemplateResponse(
        request=request,
        name="habits/detail.html",
        context={
            "user": user,
            "habit": habit,
            "streak": streak,
            "week_status": week_status,
            "checkins": sorted_checkins
        }
    )


@router.get("/{habit_id:int}/edit", response_class=HTMLResponse)
def get_edit_habit(
    request: Request,
    habit: Habit = Depends(get_user_habit),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Показывает форму редактирования привычки

    Args:
        request: Текущий HTTP-запрос
        habit: Привычка текущего пользователя
        db: Сессия базы данных
        user: Текущий пользователь

    Returns:
        HTML ответ с формой, заполненной данными привычки
    """
    categories = db.scalars(select(Category)).all()
    return templates.TemplateResponse(
        request=request,
        name="habits/form.html",
        context={
            "user": user,
            "categories": categories,
            "habit": habit
        }
    )


@router.post("/{habit_id:int}/edit")
def post_edit_habit(
    request: Request,
    title: str = Form(...),
    category_id: int = Form(...),
    target_days_per_week: int = Form(...),
    description: str = Form(""),
    habit: Habit = Depends(get_user_habit),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Проверяет данные формы и сохраняет изменения привычки

    Args:
        request: Текущий HTTP запрос
        title: Новое название привычки
        category_id: Идентификатор выбранной категории
        target_days_per_week: Целевое число дней в неделю
        description: Новое описание привычки
        habit: Привычка текущего пользователя
        db: Сессия базы данных
        user: Текущий пользователь

    Returns:
        HTML ответ с ошибкой или перенаправление к привычке

    """
    categories = db.scalars(select(Category)).all()

    try:
        form_data = HabitForm(
            title=title,
            category_id=category_id,
            target_days_per_week=target_days_per_week,
            description=description
        )
    except ValidationError as e:
        return templates.TemplateResponse(
            request=request,
            name="habits/form.html",
            context={
                "user": user,
                "categories": categories,
                "habit": habit,
                "error": e.errors()[0]["msg"]
            },
            status_code=400
        )

    category = db.get(Category, form_data.category_id)
    if not category:
        return templates.TemplateResponse(
            request=request,
            name="habits/form.html",
            context={
                "user": user,
                "categories": categories,
                "habit": habit,
                "error": "Выбранная категория не существует"
            },
            status_code=400
        )

    habit.title = form_data.title
    habit.category_id = form_data.category_id
    habit.target_days_per_week = form_data.target_days_per_week
    habit.description = form_data.description

    db.commit()

    return RedirectResponse(url=f"/main_page/habits/{habit.id}", status_code=303)


@router.post("/{habit_id:int}/delete")
def post_delete_habit(
    habit: Habit = Depends(get_user_habit),
    db: Session = Depends(get_db)
):
    """Удаляет привычку текущего пользователя

    Args:
        habit: Привычка, доступная текущему пользователю.
        db: Сессия базы данных

    Returns:
        Перенаправление к списку привычек.
    """
    db.delete(habit)
    db.commit()
    return RedirectResponse(url="/main_page/habits", status_code=303)

@router.get("/import", response_class=HTMLResponse)
def get_import_csv(
    request: Request,
    user: User = Depends(get_current_user)
):
    """Показывает форму импорта привычек из csv

    Args:
        request: Текущий HTTP запрос
        user: Текущий пользователь

    Returns:
        HTML ответ с формой импорта
    """
    return templates.TemplateResponse(
        request=request,
        name="habits/import.html",
        context={"user": user, "errors": None, "success_count": None}
    )


@router.post("/import")
async def post_import_csv(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """Проверяет csv файл и импортирует содержащиеся в нем привычки

    Args:
        request: Текущий HTTP запрос
        file: Загруженный csv файл
        db: Сессия базы данных
        user: Текущий пользователь

    Returns:
        HTML ответ с сообщением об ошибке или результате импорта
    """
    if not (file.filename or "").lower().endswith(".csv"):
        return templates.TemplateResponse(
            request=request,
            name="habits/import.html",
            context={"user": user, "errors": ["Файл должен иметь расширение .csv"]},
            status_code=400
        )

    categories = db.scalars(select(Category)).all()
    cat_map = {c.name: c.id for c in categories}

    contents = await file.read()
    try:
        valid_rows, errors = parse_habits_csv(contents, cat_map)
    except UnicodeDecodeError:
        return templates.TemplateResponse(
            request=request,
            name="habits/import.html",
            context={"user": user, "errors": ["Ошибка чтения файла (ожидается UTF-8)"]},
            status_code=400
        )

    if errors:
        return templates.TemplateResponse(
            request=request,
            name="habits/import.html",
            context={"user": user, "errors": errors},
            status_code=400
        )

    for row in valid_rows:
        db.add(Habit(
            title=row["title"],
            category_id=row["category_id"],
            target_days_per_week=row["target_days_per_week"],
            description=row["description"],
            user_id=user.id
        ))
    db.commit()

    return templates.TemplateResponse(
        request=request,
        name="habits/import.html",
        context={"user": user, "success_count": len(valid_rows), "errors": None}
    )