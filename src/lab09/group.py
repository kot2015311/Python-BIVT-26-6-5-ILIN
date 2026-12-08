from pathlib import Path
from src.lab08.models import STUDENT_FIELDS, student_from_dict, validate_student
import csv

def ensure_storage(path):
    path = Path(path)

    if path.exists():
        return

    path.parent.mkdir(parents=True, exist_ok=True)
    #Параметр parents=True создаст и папку data, если её ещё нет. exist_ok=True позволяет продолжить, если папка уже есть.

    header = ",".join(STUDENT_FIELDS) + "\n"
    path.write_text(header, encoding="utf-8")


def save_students(path, students):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)


    with path.open('w',encoding='utf-8', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=STUDENT_FIELDS)
        writer.writeheader()
        writer.writerows(students)
# Просто запись без валидации

def load_students(path):
    path = Path(path)
    ensure_storage(path)
    students = []

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(STUDENT_FIELDS):
            raise ValueError('Заголовки не совпадают')
        for number, row in enumerate(reader, start = 2):
            if None in row:
                raise ValueError(f'Лишнее значение: {row}')
            if None in row.values():
                raise ValueError(f"Значения не хватает")
            
            
        # TODO 1. Проверить, что заголовок совпадает со STUDENT_FIELDS.
        # TODO 2. Перебрать строки и проверить количество значений.
        # TODO 3. Превратить gpa в число, проверить запись
        #         через student_from_dict и добавить её в students.

    return students

