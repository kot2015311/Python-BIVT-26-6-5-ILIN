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