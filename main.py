"""Консольное приложение «Учебный центр».

Запуск:  python main.py

Данные сохраняются в файл data.json рядом с программой и загружаются
при следующем запуске.
"""

import os

from models.center import StudyCenter
from models.schedule import WEEKDAYS

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.json")


# ----------------------------------------------------------------------
# вспомогательные функции ввода
# ----------------------------------------------------------------------
def ask(prompt: str) -> str:
    return input(prompt).strip()


def ask_int(prompt: str) -> int:
    while True:
        raw = input(prompt).strip()
        try:
            return int(raw)
        except ValueError:
            print("  ! Нужно целое число. Попробуйте снова.")


def ask_float(prompt: str) -> float:
    while True:
        raw = input(prompt).strip().replace(",", ".")
        try:
            return float(raw)
        except ValueError:
            print("  ! Нужно число, например 4.5. Попробуйте снова.")


# ----------------------------------------------------------------------
# вывод
# ----------------------------------------------------------------------
def print_banner() -> None:
    print("=" * 50)
    print("       УЧЕБНЫЙ ЦЕНТР")
    print("=" * 50)


def show_menu() -> None:
    print()
    print("=" * 50)
    print("       УЧЕБНЫЙ ЦЕНТР")
    print("=" * 50)
    print("1. Показать группы")
    print("2. Показать студентов")
    print("3. Добавить студента")
    print("4. Добавить студента в группу")
    print("5. Удалить студента из группы")
    print("6. Найти студента")
    print("7. Показать преподавателей")
    print("8. Статистика группы")
    print("9. Расписание группы")
    print("0. Выход")


def print_groups(center: StudyCenter) -> None:
    if not center.groups:
        print("  Групп пока нет.")
        return
    print(f"  {'ID':>4}  {'Группа':<10} {'Специальность':<28} {'Студентов':>9}  {'Ср. балл':>8}")
    print("  " + "-" * 66)
    for group in center.groups:
        print(
            f"  {group.id:>4}  {group.name:<10} {group.speciality:<28} "
            f"{group.count_students():>9}  {group.average_grade():>8.2f}"
        )


def print_students(students: list, title: str = "Студенты") -> None:
    if not students:
        print("  Студентов не найдено.")
        return
    print(f"  {title}:")
    print(f"  {'ID':>4}  {'ФИО':<26} {'Возраст':>7}  {'Специальность':<26} {'Ср. балл':>8}")
    print("  " + "-" * 78)
    for student in students:
        groups = ", ".join(group.name for group in student.groups) or "—"
        print(
            f"  {student.id:>4}  {student.full_name:<26} {student.age:>7}  "
            f"{student.speciality:<26} {student.get_average_grade():>8.2f}  [{groups}]"
        )


def print_teachers(center: StudyCenter) -> None:
    if not center.teachers:
        print("  Преподавателей пока нет.")
        return
    print(f"  {'ID':>4}  {'ФИО':<26} {'Дисциплина':<26} {'Стаж':>5}  Группы")
    print("  " + "-" * 80)
    for teacher in center.teachers:
        groups = ", ".join(group.name for group in teacher.groups) or "—"
        print(
            f"  {teacher.id:>4}  {teacher.full_name:<26} {teacher.subject:<26} "
            f"{teacher.experience:>4}л  {groups}"
        )


# ----------------------------------------------------------------------
# действия меню
# ----------------------------------------------------------------------
def choose_group(center: StudyCenter):
    if not center.groups:
        print("  Сначала создайте учебную группу.")
        return None
    print_groups(center)
    group = center.get_group(ask_int("  ID группы: "))
    if group is None:
        print("  ! Группа с таким ID не найдена.")
    return group


def choose_student(center: StudyCenter):
    if not center.students:
        print("  Студентов пока нет.")
        return None
    print_students(center.students)
    student = center.get_student(ask_int("  ID студента: "))
    if student is None:
        print("  ! Студент с таким ID не найден.")
    return student


def action_add_student(center: StudyCenter) -> None:
    print("\n  Новый студент (пустое поле — отмена):")
    name = ask("  Имя: ")
    surname = ask("  Фамилия: ")
    if not name or not surname:
        print("  Отменено.")
        return
    age = ask_int("  Возраст: ")
    speciality = ask("  Специальность: ")
    try:
        student = center.add_student(name, surname, age, speciality)
    except ValueError as error:
        print(f"  ! {error}")
        return
    print(f"  + Студент добавлен: {student.get_info()}")
    print("  Подсказка: пункт 4 добавит его в группу.")


def action_add_student_to_group(center: StudyCenter) -> None:
    group = choose_group(center)
    if group is None:
        return
    student = choose_student(center)
    if student is None:
        return
    if group.add_student(student):
        print(f"  + {student.full_name} добавлен(а) в группу {group.name}.")
    else:
        print(f"  {student.full_name} уже состоит в группе {group.name}.")


def action_remove_student_from_group(center: StudyCenter) -> None:
    group = choose_group(center)
    if group is None:
        return
    if not group.students:
        print(f"  В группе {group.name} нет студентов.")
        return
    group.show_students()
    student_id = ask_int("  ID студента для удаления: ")
    if group.remove_student(student_id):
        print(f"  - Студент #{student_id} удалён из группы {group.name}.")
    else:
        print("  ! Такого студента в группе нет.")


def action_find_student(center: StudyCenter) -> None:
    query = ask("  Введите ID, фамилию или специальность: ")
    found = center.find_students(query)
    if not found:
        print("  Ничего не найдено.")
        return
    print_students(found, "Результаты поиска")
    for student in found:
        print(f"  → {student.get_info()}")


def action_group_statistics(center: StudyCenter) -> None:
    group = choose_group(center)
    if group is None:
        return
    print(f"\n  Статистика группы {group.name}:")
    for key, value in group.get_statistics().items():
        print(f"    {key:<24}: {value}")


def action_group_schedule(center: StudyCenter) -> None:
    group = choose_group(center)
    if group is None:
        return
    day = ask(f"  День недели ({', '.join(WEEKDAYS)}) или Enter — всё расписание: ")
    try:
        group.show_schedule(day or None)
    except ValueError as error:
        print(f"  ! {error}")


# ----------------------------------------------------------------------
# главный цикл
# ----------------------------------------------------------------------
def load_center() -> StudyCenter:
    try:
        center = StudyCenter.load(DATA_FILE)
    except (OSError, ValueError, KeyError) as error:
        print(f"  ! Не удалось прочитать {DATA_FILE}: {error}")
        center = None
    if center is None:
        print("  Демонстрационные данные подготовлены.")
        return StudyCenter.demo()
    print("  Данные загружены из data.json.")
    return center


def main() -> None:
    print_banner()
    center = load_center()

    while True:
        show_menu()
        choice = input("Выберите действие: ").strip()

        if choice == "0":
            center.save(DATA_FILE)
            print(f"\nДанные сохранены в {DATA_FILE}.")
            print("До свидания!")
            return
        if choice == "1":
            print_groups(center)
        elif choice == "2":
            print_students(center.students)
        elif choice == "3":
            action_add_student(center)
        elif choice == "4":
            action_add_student_to_group(center)
        elif choice == "5":
            action_remove_student_from_group(center)
        elif choice == "6":
            action_find_student(center)
        elif choice == "7":
            print_teachers(center)
        elif choice == "8":
            action_group_statistics(center)
        elif choice == "9":
            action_group_schedule(center)
        else:
            print("  ! Такого пункта нет. Введите число от 0 до 9.")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nРабота прервана.")
