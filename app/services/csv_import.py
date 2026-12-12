import csv
import io
from pydantic import ValidationError
from app.schemas import CSVHabitRow

def parse_habits_csv(file_bytes: bytes, category_map: dict[str, int]):
    """Проверяет строки csv и связывает категории с их идентификаторами

    Args:
        file_bytes: Содержимое csv файла в байтах.
        category_map: Словарь названий категорий и их идентификаторов.

    Returns:
        Кортеж из корректных строк привычек и списка ошибок.
    """
    text = file_bytes.decode('utf-8-sig')
    reader = csv.DictReader(io.StringIO(text))

    required_fields = {"title", "category", "target_days_per_week"}

    if not reader.fieldnames or not required_fields.issubset(set(reader.fieldnames)):
        return [], ["Неверная структура файла"]

    valid_rows = []
    errors = []

    for row_idx, row in enumerate(reader, start=2):
        try:
            parsed = CSVHabitRow(
                title=(row.get("title") or "").strip(),
                category=(row.get("category") or "").strip(),
                target_days_per_week=(row.get("target_days_per_week") or "").strip(),
                description=(row.get("description") or "").strip()
            )
        except ValidationError as e:
            errors.append(f"Строка {row_idx}: {e.errors()[0]['msg']}")
            continue

        cat_id = category_map.get(parsed.category)
        if not cat_id:
            errors.append(f"Строка {row_idx}: категория '{parsed.category}' не найдена")
            continue

        valid_rows.append({
            "title": parsed.title,
            "category_id": cat_id,
            "target_days_per_week": parsed.target_days_per_week,
            "description": parsed.description
        })

    return valid_rows, errors