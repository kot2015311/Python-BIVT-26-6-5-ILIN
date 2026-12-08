# ЛР9 — CSV-хранилище студентов и CLI

Цель работы:
Научиться хранить записи студентов в CSV, добавлять, читать, обновлять и удалять записи. Для проверки данных используется модель студента из ЛР8, для командной строки — `argparse`.

## Установка и запуск

Достаточно стандартной библиотеки Python. Все команды запускаются из корня репозитория.

```powershell
python -m src.lab09.cli_students --help
python -m src.lab09.group
```

## Структура

```text
src/lab09/group.py                # CSV, работа с записями и статистика
src/lab09/cli_students.py         # команды list, add, find, remove, update, stats
src/lab08/models.py              # валидация и форматирование записи
data/lab09/students.csv           # основная база
data/lab09/test_add_student.csv   # пример с двумя студентами
images/lab09/                    # скриншоты проверок
```

## Задание А — работа с CSV

CSV хранится в UTF-8. Заголовок и содержимое тестового файла:

```csv
fio,birthdate,group,gpa
Иванов Иван,2007-10-10,26-6-5,4.3
Петров Пётр,2008-02-15,26-6-5,4.8
```

![Тестовый CSV](../../images/lab09/test_student.png)

- `ensure_storage(path)` создаёт отсутствующий файл с заголовком и нужные папки.
- `load_students(path)` проверяет заголовок и число ячеек в записи, приводит GPA к `float` и проверяет данные через модель ЛР8. `save_students(path, students)` записывает заголовок и переданные строки через `csv.DictWriter`.
- `add_student(path, student)` проверяет запись и отклоняет точное совпадение ФИО с уже существующей записью.
- `list_students(path, sort_by=None)` возвращает записи в порядке файла или сортирует их по `fio` либо по возрастанию `gpa`.
- `find_students(path, substr)` ищет подстроку в ФИО без учёта регистра. При отсутствии совпадений возвращает пустой список.
- `update_student(path, fio, **fields)` обновляет первую запись с точным совпадением ФИО и возвращает `True`. Если записи нет, возвращает `False`.
- `remove_student(path, fio)` удаляет все записи с точным совпадением ФИО и возвращает их количество.
- `stats(path)` считает количество студентов, минимум, максимум и среднее GPA, количество студентов в каждой группе и топ-5 по убыванию GPA.

Фактический вывод `python -m src.lab09.group` (демонстрация перезаписывает `data/lab09/test_add_student.csv`):

```text
True
Список и поиск — OK
Обновление и удаление — OK
Статистика — OK
```

![Проверка функций group.py](../../images/lab09/group.png)

## Задание Б — команды

Актуальный вывод приведён в текстовых блоках. На отдельных ранних скриншотах ещё видны прежние сообщения об ошибках.

Флаг `--db` указывается перед подкомандой. По умолчанию используется `data/lab09/students.csv`. Если этого файла нет, первая команда, читающая базу, создаст его с заголовком.

Для примеров ниже сделаем копию тестового CSV:

```powershell
$db = Join-Path ([System.IO.Path]::GetTempPath()) ([System.Guid]::NewGuid().ToString() + ".csv")
Copy-Item data/lab09/test_add_student.csv $db
python -m src.lab09.cli_students --db $db add --fio "Соколов Максим" --birthdate 2008-02-15 --group 26-6-5 --gpa 4.1
python -m src.lab09.cli_students --db $db list
```

```text
Добавление прошло успешно
Иванов И. (26-6-5), 19 лет, GPA 4.30
Петров П. (26-6-5), 18 лет, GPA 4.80
Соколов М. (26-6-5), 18 лет, GPA 4.10
```

![Добавление и список](../../images/lab09/01_add_lis.png)

### Сортировка и поиск

```powershell
python -m src.lab09.cli_students --db $db list --sort fio
python -m src.lab09.cli_students --db $db list --sort gpa
```

Вывод второй команды:

```text
Соколов М. (26-6-5), 18 лет, GPA 4.10
Иванов И. (26-6-5), 19 лет, GPA 4.30
Петров П. (26-6-5), 18 лет, GPA 4.80
```

Поиск по части ФИО без учёта регистра:

```powershell
python -m src.lab09.cli_students --db $db find --q сОкОлОв
```

```text
Соколов М. (26-6-5), 18 лет, GPA 4.10
```

![Сортировка по GPA](../../images/lab09/02_sort_find.png)

![Успешный поиск по части ФИО](../../images/lab09/06_find.png)

### Обновление и удаление

```powershell
python -m src.lab09.cli_students --db $db update --fio "Соколов Максим" --gpa 4.9
python -m src.lab09.cli_students --db $db remove --fio "Соколов Максим"
python -m src.lab09.cli_students --db $db remove --fio "Соколов Максим"
```

```text
Запись обновлена
Удалено записей:1
Удалено записей:0
```

![Обновление и удаление](../../images/lab09/03_update_remove.png)

### Статистика

```powershell
python -m src.lab09.cli_students --db $db stats
```

```text
Всего студентов: 2
Минимальный балл: 4.3
Максимальный балл: 4.8
Средний балл: 4.55
Группы: {'26-6-5': 2}
Топ 5 студентов: [{'fio': 'Петров Пётр', 'gpa': 4.8}, {'fio': 'Иванов Иван', 'gpa': 4.3}]
```

## Ошибки

При добавлении студента с GPA `7.123` или повторном добавлении Петрова CLI выводит в stderr:

```text
Ошибка: Student: gpa должно быть в диапазоне [0, 5]
Ошибка: Студент с таким ФИО уже существует
```

Оба запуска завершились с кодом 1. Содержимое CSV после них совпало с исходным. При чтении CSV неверный заголовок, лишняя или недостающая ячейка и нечисловой GPA также вызывают `ValueError`.

![Ошибка GPA вне диапазона и код возврата 1](../../images/lab09/07_invalid_gpa.png)
![Статистика и попытка добавить дубликат](../../images/lab09/05_stats_duplicate.png)

## Сценарий проверки

Шесть команд подряд на свежей копии базы `$db`:

```text
PS> python -m src.lab09.cli_students --db $db add --fio "Соколов Максим" --birthdate 2008-02-15 --group 26-6-5 --gpa 4.1
Добавление прошло успешно

PS> python -m src.lab09.cli_students --db $db list --sort gpa
Соколов М. (26-6-5), 18 лет, GPA 4.10
Иванов И. (26-6-5), 19 лет, GPA 4.30
Петров П. (26-6-5), 18 лет, GPA 4.80

PS> python -m src.lab09.cli_students --db $db find --q сОкОлОв
Соколов М. (26-6-5), 18 лет, GPA 4.10

PS> python -m src.lab09.cli_students --db $db update --fio "Соколов Максим" --gpa 4.9
Запись обновлена

PS> python -m src.lab09.cli_students --db $db remove --fio "Соколов Максим"
Удалено записей:1

PS> python -m src.lab09.cli_students --db $db stats
Всего студентов: 2
Минимальный балл: 4.3
Максимальный балл: 4.8
Средний балл: 4.55
Группы: {'26-6-5': 2}
Топ 5 студентов: [{'fio': 'Петров Пётр', 'gpa': 4.8}, {'fio': 'Иванов Иван', 'gpa': 4.3}]
```

Итоговый [students.csv](../../data/lab09/students.csv):

```csv
fio,birthdate,group,gpa
Иванов Иван,2007-10-10,26-6-5,4.3
Петров Пётр,2008-02-15,26-6-5,4.8
```
