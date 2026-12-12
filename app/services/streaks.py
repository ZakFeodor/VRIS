from datetime import date, timedelta

WEEKDAYS_RU = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]

def calculate_streak(checkin_dates, today=None):
    """Считает текущую непрерывную серию отметок

    Args:
        checkin_dates: Даты выполненных отметок
        today: Дата, относительно которой считается серия

    Returns:
        Количество последовательных дней в текущей серии
    """
    if checkin_dates is None:
        return 0

    dates_set = set(checkin_dates)
    current = today if today else date.today()

    if current in dates_set:
        start_date = current
    elif current-timedelta(days=1) in dates_set:
        start_date = current-timedelta(days=1)
    else:
        return 0
    streak = 0

    while start_date in dates_set:
        start_date = start_date - timedelta(days=1)
        streak = streak + 1

    return streak

def get_recent_days_status(
    checkin_dates,
    days: int = 7,
    today: date | None = None
):
    """Формирует статус отметок за последние дни

    Args:
        checkin_dates: Даты выполненных отметок
        days: Количество дней для отображения
        today: Последняя дата периода; по умолчанию используется сегодня

    Returns:
        Список словарей со статусом каждого дня периода
    """
    if today is None:
        today = date.today()

    dates_set = set(checkin_dates)
    result = []

    for i in range(days-1, -1, -1):
        target_date = today - timedelta(days=i)

        result.append({
            "date": target_date,
            "day_name": WEEKDAYS_RU[target_date.weekday()],
            "day_number": target_date.day,
            "is_done": target_date in dates_set,
            "is_today": (target_date == today)
        })

    return result
