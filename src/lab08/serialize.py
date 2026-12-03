import json
import csv
from src.lab08.models import student_to_dict, student_from_dict, STUDENT_FIELDS


def students_to_json(students: list[dict], path) -> None:
    data = []
    for student in students:
        student_r = student_to_dict(student)
        data.append(student_r)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def students_from_json(path) -> list[dict]:
    with open(path, encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data,list):
        raise ValueError('data ожидался список')
    students = []
    for number, record in enumerate(data, start=1):
        try:
            student = student_from_dict(record)
        except ValueError as exc:
            raise ValueError(f'Запись №{number}: {exc}') from exc
        students.append(student)
    return students


def students_from_csv(path) -> list[dict]:
    students = []

    with open(path, encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(STUDENT_FIELDS):
            raise ValueError('Student: неверный ввод столбцов')
        for number, row in enumerate(reader, start=2):
            try:
                if None in row or any(value is None for value in row.values()):
                    raise ValueError('Student: неверные значения') 
                row['gpa'] = float(row['gpa'])
                student = student_from_dict(row)
                students.append(student)
            except ValueError as exc:
                raise ValueError(f'Запись №{number}: {exc}') from exc
    return students


if __name__ == "__main__":
    from src.lab08.models import update_student

    students = students_from_json("data/lab08/students_input.json")
    students_to_json(students, "data/lab08/students_output.json")
    restored = students_from_json("data/lab08/students_output.json")
    assert restored == students
    print(f"JSON: восстановлено записей: {len(restored)}")

    for bad_path in ("students_bad_date.json", "students_bad.json"):
        try:
            students_from_json(f"data/lab08/{bad_path}")
        except ValueError as exc:
            print(f"{bad_path}: {exc}")
        else:
            raise AssertionError(f"Ожидалась ошибка в {bad_path}")

    loaded = students_from_csv("data/lab08/students.csv")
    assert len(loaded) == 1
    original = loaded[0]
    assert type(original["gpa"]) is float and original["gpa"] == 4.5
    updated = update_student(original, gpa=4.8)
    assert original["gpa"] == 4.5 and updated["gpa"] == 4.8
    assert updated is not original
    print(f"CSV: GPA {original['gpa']}, тип {type(original['gpa']).__name__}")
    print(f"Обновление: исходный GPA {original['gpa']}, новый GPA {updated['gpa']}")
