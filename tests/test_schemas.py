import pytest
from pydantic import ValidationError
from app.schemas import HabitForm

def test_habit_form_valid():
    """Проверяет создание формы с корректными данными привычки.

    Args:
        None.

    Returns:
        None.
    """
    form = HabitForm(
        title="Пить сок",
        category_id=1,
        target_days_per_week=5,
        description="Каждый день"
    )
    assert form.title == "Пить сок"
    assert form.target_days_per_week == 5

def test_habit_form_invalid_days():
    """Проверяет отклонение числа дней вне допустимого диапазона.

    Args:
        None.

    Returns:
        None.
    """
    with pytest.raises(ValidationError):
        HabitForm(
            title="Бег",
            category_id=1,
            target_days_per_week=10
        )