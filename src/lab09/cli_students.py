import argparse
import sys

from src.lab08.models import format_student
from src.lab09.group import add_student, find_students, list_students, remove_student, stats, update_student


def main(argv=None):
    
    parser = argparse.ArgumentParser(description="Работа со списком студентов")
    parser.add_argument("--db", default="data/lab09/students.csv")
    
    commands = parser.add_subparsers(dest="command", required=True)
    
    list_parser = commands.add_parser("list", help="Показать студентов")
    list_parser.add_argument('--sort', choices=['fio','gpa'], help='Сортировка по фио и гпа')

    add_parser = commands.add_parser("add",  help="Добавить студента")
    add_parser.add_argument("--fio", required=True)
    add_parser.add_argument("--birthdate", required=True)
    add_parser.add_argument("--group", required=True)
    add_parser.add_argument("--gpa", required=True)

    find_parser = commands.add_parser("find", help="Найти студентов по ФИО")
    find_parser.add_argument("--q", required=True, help="Подстрока в ФИО")

    remove_parser = commands.add_parser("remove", help="Удалить студента по ФИО")
    remove_parser.add_argument("--fio", required=True)

    update_parser = commands.add_parser('update', help = 'Обновить запись')
    update_parser.add_argument('--fio',required=True)
    update_parser.add_argument('--birthdate',required=False)
    update_parser.add_argument('--group',required=False)
    update_parser.add_argument('--gpa',required=False)
    
    stats_parser = commands.add_parser("stats", help="Показать статистику по студентам")

    
    
    args = parser.parse_args(argv)
    if args.command == "list":
        for student in list_students(args.db, args.sort):
            print(format_student(student))

    elif args.command == "find":
        for student in find_students(args.db, args.q):
            print(format_student(student))

    elif args.command == 'add':
        student = {
            'fio': args.fio,
            'birthdate': args.birthdate,
            'group': args.group,
            'gpa': float(args.gpa),
        }
        add_student(args.db, student)
        print("Добавление прошло успешно")

    elif args.command == 'remove':
        count = remove_student(args.db,args.fio)
        print(f'Удалено записей:{count}')

    elif args.command == "update":
        fields = {}
        if args.gpa is not None:
            fields["gpa"] = float(args.gpa)
        if args.birthdate is not None:
            fields['birthdate'] = args.birthdate
        if args.group is not None:
            fields['group'] = args.group
        updated = update_student(args.db, args.fio, **fields)
        if updated:
            print("Запись обновлена")
        else:
            print("Студент не найден")
    elif args.command == 'stats':
        report = stats(args.db)
        print(f"Всего студентов: {report['count']}")
        print(f"Минимальный балл: {report['min_gpa']}")
        print(f"Максимальный балл: {report['max_gpa']}")
        print(f"Средний балл: {report['avg_gpa']}")
        print(f"Группы: {report['groups']}")
        print(f"Топ 5 студентов: {report['top_5_students']}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError) as exc:
        # OSError - ошибка при работе с файлом
        # file=sys.stderr отправляет сообщение в отдельный поток для ошибок.
        print(f"Ошибка: {exc}", file=sys.stderr)
        raise SystemExit(1) from None
