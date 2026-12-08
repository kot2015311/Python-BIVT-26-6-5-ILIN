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
    ensure_storage(path) # 	если CSV отсутствует, создаёт нужные папки и файл с заголовком
    students = []

    with path.open("r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file) # читаем файл 
        if reader.fieldnames != list(STUDENT_FIELDS): 
            raise ValueError('Заголовки не совпадают')
        for number, row in enumerate(reader, start = 2): # берем номер строки и ее значение и проверяем их
            if None in row:
                raise ValueError(f'Строка {number} лишнее значение: {row}')
            if None in row.values():
                raise ValueError(f"Строка: {number} не хватает значения")
            row['gpa'] = float(row['gpa'])
            students.append(student_from_dict(row))
    return students


def add_student(path, student):
    validate_student(student)
    students = load_students(path)
    for existing in students:
        if existing['fio'] == student['fio']:
            raise ValueError("Студент с таким ФИО уже существует")
    students.append(student)
    save_students(path,students)


def list_students(path, sort_by=None):
    students = load_students(path)
    
    if sort_by is None:
        return students
    if sort_by == 'fio':
        students = sorted(students, key = lambda student: student['fio'])
        return students
    if sort_by == 'gpa':
        students = sorted(students, key = lambda student: student['gpa'])
        return students
    raise ValueError('Неверная сортировка')


def find_students(path, substr):
    students = load_students(path)
    found = []

    for student in students:
        if substr.casefold() in (student['fio']).casefold():
            found.append(student)
    return found


def remove_student(path, fio):
    students = load_students(path)
    remaining = []
    count = 0
    for student in students:
        if  fio != student['fio']:
            remaining.append(student)
        else:
            count+=1
    if count>0:
        save_students(path, remaining)
    return count


def update_student(path, fio, **fields):
    for field in fields:
        if field not in STUDENT_FIELDS:
            raise KeyError("Неверное значение fields")

    students = load_students(path)

    for index, student in enumerate(students):
        if student['fio'] == fio:
            student_copy = student.copy()
            student_copy.update(fields)
            validate_student(student_copy)
            students[index] = student_copy
            save_students(path, students)
            return True
    return False

def stats(path):
    students = load_students(path)
    grades = []
    count = len(students)
    groups = {}
    for student in students:
        grades.append(student['gpa'])
        group = student['group']
        groups[group] = groups.get(group,0) + 1
    if grades:
        min_gpa = min(grades)
        max_gpa = max(grades)
        avg_gpa = sum(grades)/len(grades)
    else:
        min_gpa = None
        max_gpa = None
        avg_gpa = None
    
    students = sorted(students, key = lambda student: student['gpa'], reverse=True)
    top_5_students = []

    for student in students[:5]:
        top5 = {'fio':student['fio'], 'gpa':student['gpa']}
        top_5_students.append(top5)
    students_info = {
        'count':count,
        'min_gpa':min_gpa,
        'max_gpa':max_gpa,
        'avg_gpa':avg_gpa,
        'groups':groups,
        "top_5_students":top_5_students
    }
    return students_info



if __name__ == '__main__':
    path = "data/lab09/test_add_student.csv"
    first = {"fio": "Иванов Иван", "birthdate": "2007-10-10",
            "group": "26-6-5", "gpa": 4.3}
    second = {"fio": "Петров Пётр", "birthdate": "2008-02-15",
            "group": "26-6-5", "gpa": 4.8}

    save_students(path, [first])
    add_student(path, second)

    print(load_students(path) == [first, second])
    
    
    # Петров первым в файле, Иванов первым по ФИО и по оценке.
    save_students(path, [second, first])

    assert list_students(path) == [second, first]
    assert list_students(path, sort_by="fio") == [first, second]
    assert list_students(path, sort_by="gpa") == [first, second]
    assert load_students(path) == [second, first]

    assert find_students(path, "иВаН") == [first]
    assert find_students(path, "Сидоров") == []

    print("Список и поиск — OK")
    
    
    duplicate = {**first, "gpa": 4.5}
    save_students(path, [first, second, duplicate])

    assert update_student(path, first["fio"], gpa=4.8) is True
    updated = {**first, "gpa": 4.8}
    assert load_students(path) == [updated, second, duplicate]
    assert update_student(path, "Сидров Сидр", gpa=4.8) is False

    assert remove_student(path, first["fio"]) == 2
    assert load_students(path) == [second]
    assert remove_student(path, first["fio"]) == 0

    print("Обновление и удаление — OK")
    
    save_students(path, [first, second])
    report = stats(path)

    assert report["count"] == 2
    assert report["min_gpa"] == 4.3
    assert report["max_gpa"] == 4.8
    assert report["groups"] == {"26-6-5": 2}
    assert report["top_5_students"] == [
        {"fio": "Петров Пётр", "gpa": 4.8},
        {"fio": "Иванов Иван", "gpa": 4.3},
    ]

    print("Статистика — OK")