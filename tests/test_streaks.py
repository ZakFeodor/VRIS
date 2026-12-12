from datetime import date, timedelta
from app.services.streaks import calculate_streak

def test_streak_continuous_success():
    """Проверяет подсчет серии непрерывных отметок.
    """
    today = date(2026, 12, 10)
    checkins = [
        today,
        today - timedelta(days=1),
        today - timedelta(days=2)
    ]
    assert calculate_streak(checkins, today=today) == 3

def test_streak_broken_by_gap():
    """Проверяет сброс серии при пропуске дней.
    """
    today = date(2026, 12, 10)
    checkins = [
        today - timedelta(days=3),
        today - timedelta(days=4)
    ]
    assert calculate_streak(checkins, today=today) == 0