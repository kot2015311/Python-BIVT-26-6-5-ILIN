# ЛР8 - Модель данных без классов: запись Student как словарь, валидация и сериализация

Цель работы:
Научиться описывать модель данных без классов — как словарь с фиксированным набором ключей, — реализовывать функции-конструкторы и валидацию, сериализовывать/десериализовывать записи в JSON.

## Задание А

### Функции

- `make_student(fio, birthdate, group, gpa) -> dict` — собрать запись, проверив каждое поле
- `validate_student(rec) -> None` — проверить готовый словарь: набор ключей и значения; при ошибке — `ValueError`
- `student_age(rec, today=None) -> int` — полных лет на дату `today` (по умолчанию `date.today()`);
  человек, родившийся `2007-09-20`, на `2026-09-19` ещё не отметил день рождения
- `format_student(rec) -> str` — красивый вывод: `Иванов И.И. (БИВТ-26-6-1), 19 лет, GPA 4.30`
- `student_to_dict(rec) -> dict` — **копия** записи (не та же самая!) для сериализации
- `student_from_dict(d) -> dict` — десериализация: взять из словаря ровно нужные ключи, привести `gpa` к `float`, провалидировать

### Код 

```py
from datetime import date

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def validate_student(rec: dict) -> None:
    if not isinstance(rec, dict):
        raise ValueError("Student: ожидался словарь")
    
    if set(rec.keys()) != set(STUDENT_FIELDS):
        raise ValueError("Student: некорректные поля")
    
    fio = rec['fio']
    if not isinstance(fio,str):
        raise ValueError("Student: fio должно быть строкой")
    if fio.strip() == '':
        raise ValueError("Student: fio не должно быть пустым")

    birthdate = rec['birthdate']
    if not isinstance(birthdate,str):
        raise ValueError("Student: birthdate должно быть строкой")
    if birthdate.strip() == '':
        raise ValueError("Student: birthdate не должно быть пустым")
    try:
        parsed_date = date.fromisoformat(birthdate)
    except ValueError:
        raise ValueError("Student: birthdate ожидалась существующая дата")
    if birthdate != parsed_date.isoformat():
        raise ValueError("Student: birthdate должно быть в формате YYYY-MM-DD")
    if parsed_date > date.today():
        raise ValueError("Student: birthdate не может быть в будущем")
    
    group = rec['group']
    if not isinstance(group,str):
        raise ValueError("Student: group должно быть строкой")
    if group.strip() == '':
        raise ValueError("Student: group не должно быть пустым")
    
    gpa = rec['gpa']
    if type(gpa) not in (int, float):
        raise ValueError("Student: gpa должно быть числом")
    if not (0 <= gpa <= 5):
        raise ValueError("Student: gpa должно быть в диапазоне [0, 5]")


def make_student(fio, birthdate, group, gpa) -> dict:
    rec={
        'fio':fio,
        'birthdate':birthdate,
        'group':group,
        'gpa':gpa
    }
    validate_student(rec)
    rec['gpa'] = float(gpa)
    return rec


def student_age(rec: dict, today=None) -> int:
    born = date.fromisoformat(rec["birthdate"])

    if today is None:
        today = date.today()
    
    if today < born:
        raise ValueError("Дата расчёта возраста раньше даты рождения")

    years = today.year - born.year
    if (today.month, today.day) < (born.month, born.day):
        years = today.year - born.year - 1

    return years


def student_to_dict(rec):
    validate_student(rec)
    return rec.copy()


def student_from_dict(d: dict) -> dict:
    if not isinstance(d, dict):
        raise ValueError("Student: ожидался словарь")
    for i in STUDENT_FIELDS:
        if i not in d:
            raise ValueError(f"Student: ожидался ключ {i}")
    return make_student(d['fio'],d['birthdate'],d['group'],d['gpa'])


def format_student(rec: dict) -> str:
    parts = rec["fio"].split()
    surname = parts[0].title()
    age = student_age(rec)

    initials = ""
    for word in parts[1:3]:
        initials += word[0].upper() + '.'

    name = surname
    if initials:
        name += " " + initials

    return f"{name} ({rec['group']}), {age} лет, GPA {rec['gpa']:.2f}"


def update_student(rec: dict, **fields) -> dict:
    for field in fields:
        if field not in STUDENT_FIELDS:
            raise KeyError(field)

    updated = rec.copy()

    updated.update(fields)
    validate_student(updated)
    return updated


if __name__ == '__main__':
    student = make_student(
    "Иванов Иван Иванович",
    "2007-09-20",
    "БИВТ-26-6-5",
    4
    )

    print(student['gpa'])
    print(type(student['gpa']))
    print(validate_student(student))
    
    assert student_age(student, date(2026, 9, 19)) == 18
    assert student_age(student, date(2026, 9, 20)) == 19
    print("Возраст проверен")
    
    saved = student_to_dict(student)
    assert saved == student
    assert saved is not student
    
    restored = student_from_dict({**saved, "gpa": 4, "email": "a@b.ru"})
    assert restored == student
    assert type(restored["gpa"]) is float
    
    print(format_student(student))
    
    improved = update_student(student, gpa=4.8)
    assert improved["gpa"] == 4.8
    assert student["gpa"] == 4.0
    assert improved is not student
    print('Проверка прошла')
```
![Проверка модели студента](../../images/lab08/models.png)

# Задание B 

### `students_to_json(students, path)`

Сохраняет список записей в JSON: массив объектов, `ensure_ascii=False`, `indent=2`.

### `students_from_json(path) -> list[dict]`

-   читает JSON-массив
-   каждую запись прогоняет через `student_from_dict`
-   используется политика **strict**. Чтение останавливается на первой ошибочной записи и поднимает `ValueError` с её номером и причиной. Нумерация записей JSON начинается с 1.

### Код 
```py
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
```

![Первичная проверка JSON и CSV](../../images/lab08/serialize.png)

## Запуск и результаты

Из корня репозитория:

```powershell
python -m src.lab08.models
python -m src.lab08.serialize
```

Демонстрация читает [students_input.json](../../data/lab08/students_input.json),
сохраняет данные в [students_output.json](../../data/lab08/students_output.json)
и перечитывает результат для сравнения. Во второй записи на входе GPA равен
`4`, а после чтения и записи — `4.0`.

Входная запись:

```json
{"fio": "Иванов Иван Иванович", "birthdate": "2008-11-22", "group": "26-6-6", "gpa": 4}
```

Выходная запись:

```json
{"fio": "Иванов Иван Иванович", "birthdate": "2008-11-22", "group": "26-6-6", "gpa": 4.0}
```

В [students_bad_date.json](../../data/lab08/students_bad_date.json) у второй
записи указана несуществующая дата `2003-02-30`. В
[students_bad.json](../../data/lab08/students_bad.json) у второй записи GPA вне
диапазона. Демонстрация читает файлы по отдельности и выводит причину каждой ошибки.

## Задание со звёздочкой

`students_from_csv` читает [students.csv](../../data/lab08/students.csv) через
`csv.DictReader`, проверяет заголовок и количество ячеек. В цикле чтения
`row["gpa"] = float(row["gpa"])` преобразует строку в число перед вызовом
`student_from_dict`.

`update_student` применяет изменения к копии словаря и проверяет результат.
Неизвестное поле вызывает `KeyError`, неверное значение — `ValueError`.
В демонстрации исходный GPA остаётся `4.5`, а в новой записи становится `4.8`.

![alt text](../../images/lab08/results.png)
