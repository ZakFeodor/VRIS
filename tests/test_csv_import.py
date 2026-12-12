from app.services.csv_import import parse_habits_csv

def test_csv_import_valid_data():
    """Проверяет импорт корректной строки csv
    """
    csv_bytes = (
        "title,category,target_days_per_week,description\n"
        "Читать книгу,Учеба,7,20 страниц\n"
    ).encode("utf-8")

    categories = {"Учеба": 1}
    valid_rows, errors = parse_habits_csv(csv_bytes, categories)

    assert len(errors) == 0
    assert len(valid_rows) == 1
    assert valid_rows[0]["title"] == "Читать книгу"
    assert valid_rows[0]["category_id"] == 1

def test_csv_import_invalid_data():
    """Проверяет отклонение строки с неверными значениями.
    """
    csv_bytes = (
        "title,category,target_days_per_week,description\n"
        "Бег,Несуществующая,12,Без отдыха\n"
    ).encode("utf-8")

    categories = {"Спорт": 2}
    valid_rows, errors = parse_habits_csv(csv_bytes, categories)

    assert len(valid_rows) == 0
    assert len(errors) > 0


def test_csv_import_handles_missing_cells_as_validation_errors():
    """Проверяет обработку отсутствующих ячеек в csv
    """
    csv_bytes = (
        "title,category,target_days_per_week,description\n"
        "Читать книгу,Учеба\n"
    ).encode("utf-8")

    valid_rows, errors = parse_habits_csv(csv_bytes, {"Учеба": 1})

    assert valid_rows == []
    assert errors

