"""Учебный центр: хранилище всех объектов и работа с JSON."""

import json
import os

from models.course import Course
from models.group import Group
from models.schedule import Schedule
from models.student import Student
from models.teacher import Teacher


class StudyCenter:
    """Фасад над моделями: списки студентов, преподавателей, групп и курсов."""

    def __init__(self) -> None:
        self.students: list[Student] = []
        self.teachers: list[Teacher] = []
        self.groups: list[Group] = []
        self.courses: list[Course] = []
        self.schedule: list[Schedule] = []

    # ------------------------------------------------------------------
    # создание объектов
    # ------------------------------------------------------------------
    def add_student(self, name: str, surname: str, age: int, speciality: str = "") -> Student:
        student = Student(name, surname, age, speciality)
        self.students.append(student)
        return student

    def add_teacher(self, name: str, surname: str, age: int, subject: str, experience: int) -> Teacher:
        teacher = Teacher(name, surname, age, subject, experience)
        self.teachers.append(teacher)
        return teacher

    def add_group(self, name: str, speciality: str = "") -> Group:
        group = Group(name, speciality)
        self.groups.append(group)
        return group

    def add_course(self, title: str, hours: int, description: str = "", teacher=None) -> Course:
        course = Course(title, hours, description, teacher)
        self.courses.append(course)
        return course

    def add_lesson(self, weekday: str, time: str, subject: str, teacher, group, room: str = "") -> Schedule:
        lesson = Schedule(weekday, time, subject, teacher, group, room)
        group.add_lesson(lesson)
        self.schedule.append(lesson)
        return lesson

    # ------------------------------------------------------------------
    # поиск
    # ------------------------------------------------------------------
    def get_student(self, student_id: int):
        return next((student for student in self.students if student.id == student_id), None)

    def get_group(self, group_id: int):
        return next((group for group in self.groups if group.id == group_id), None)

    def get_teacher(self, teacher_id: int):
        return next((teacher for teacher in self.teachers if teacher.id == teacher_id), None)

    def get_course(self, course_id: int):
        return next((course for course in self.courses if course.id == course_id), None)

    def find_students(self, query: str) -> list[Student]:
        """Найти студентов по всему центру: id, имя, фамилия или специальность."""
        query = str(query).strip().lower()
        if not query:
            return []
        return [
            student for student in self.students
            if str(student.id) == query
            or query in student.full_name.lower()
            or query in student.speciality.lower()
        ]

    # ------------------------------------------------------------------
    # сводная информация
    # ------------------------------------------------------------------
    def average_grade(self) -> float:
        if not self.students:
            return 0.0
        total = sum(student.get_average_grade() for student in self.students)
        return round(total / len(self.students), 2)

    # ------------------------------------------------------------------
    # сохранение / загрузка JSON
    # ------------------------------------------------------------------
    def to_dict(self) -> dict:
        return {
            "students": [student.to_dict() for student in self.students],
            "teachers": [teacher.to_dict() for teacher in self.teachers],
            "groups": [group.to_dict() for group in self.groups],
            "courses": [course.to_dict() for course in self.courses],
            "schedule": [lesson.to_dict() for lesson in self.schedule],
        }

    def save(self, path: str) -> None:
        directory = os.path.dirname(os.path.abspath(path))
        os.makedirs(directory, exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            json.dump(self.to_dict(), file, ensure_ascii=False, indent=2)

    @classmethod
    def load(cls, path: str):
        """Загрузить центр из JSON. Возвращает None, если файла нет."""
        if not os.path.exists(path):
            return None
        with open(path, encoding="utf-8") as file:
            raw = json.load(file)

        center = cls()
        for item in raw.get("students", []):
            center.students.append(
                Student(
                    item["name"], item["surname"], item["age"],
                    item.get("speciality", ""), item["id"], item.get("grades", []),
                )
            )
        for item in raw.get("teachers", []):
            center.teachers.append(
                Teacher(
                    item["name"], item["surname"], item["age"],
                    item.get("subject", ""), item.get("experience", 0), item["id"],
                )
            )

        students_by_id = {student.id: student for student in center.students}
        teachers_by_id = {teacher.id: teacher for teacher in center.teachers}

        for item in raw.get("groups", []):
            group = Group(item["name"], item.get("speciality", ""), item["id"])
            for student_id in item.get("student_ids", []):
                student = students_by_id.get(student_id)
                if student is not None:
                    group.add_student(student)
            curator = teachers_by_id.get(item.get("curator_id"))
            if curator is not None:
                group.set_curator(curator)
            center.groups.append(group)

        groups_by_id = {group.id: group for group in center.groups}

        for item in raw.get("courses", []):
            course = Course(
                item["title"], item["hours"], item.get("description", ""),
                teachers_by_id.get(item.get("teacher_id")), item["id"],
            )
            for group_id in item.get("group_ids", []):
                group = groups_by_id.get(group_id)
                if group is not None:
                    group.add_course(course)
            center.courses.append(course)

        for item in raw.get("schedule", []):
            group = groups_by_id.get(item.get("group_id"))
            if group is None:
                continue
            lesson = Schedule(
                item["weekday"], item["time"], item["subject"],
                teachers_by_id.get(item.get("teacher_id")), group,
                item.get("room", ""), item.get("id"),
            )
            group.add_lesson(lesson)
            center.schedule.append(lesson)

        for model, objects in (
            (Student, center.students),
            (Teacher, center.teachers),
            (Group, center.groups),
            (Course, center.courses),
            (Schedule, center.schedule),
        ):
            model._ids.sync(max((obj.id for obj in objects), default=0))
        return center

    # ------------------------------------------------------------------
    # демонстрационные данные
    # ------------------------------------------------------------------
    @classmethod
    def demo(cls) -> "StudyCenter":
        """Собрать готовый учебный центр: 5+ студентов, 2 преподавателя, 2 группы, 2+ курса."""
        center = cls()

        petrov = center.add_teacher("Пётр", "Петров", 45, "Математика", 18)
        smirnova = center.add_teacher("Анна", "Смирнова", 38, "Программирование", 12)
        kuznetsova = center.add_teacher("Ирина", "Кузнецова", 29, "Базы данных", 6)

        group_is = center.add_group("ИС-21", "Информационные системы")
        group_pr = center.add_group("ПР-22", "Программирование")

        ivanov = center.add_student("Иван", "Иванов", 18, "Информационные системы")
        petrova = center.add_student("Мария", "Петрова", 17, "Информационные системы")
        sidorov = center.add_student("Алексей", "Сидоров", 19, "Информационные системы")
        kozlova = center.add_student("Екатерина", "Козлова", 18, "Информационные системы")
        morozov = center.add_student("Дмитрий", "Морозов", 20, "Программирование")
        volkova = center.add_student("Ольга", "Волкова", 18, "Программирование")

        for grade in (5, 4, 5, 4):
            ivanov.add_grade(grade)
        for grade in (5, 5, 4, 5):
            petrova.add_grade(grade)
        for grade in (3, 4, 4, 3):
            sidorov.add_grade(grade)
        for grade in (4, 4, 5, 4):
            kozlova.add_grade(grade)
        for grade in (5, 4, 3, 5):
            morozov.add_grade(grade)
        for grade in (4, 3, 4, 4):
            volkova.add_grade(grade)

        for student in (ivanov, petrova, sidorov, kozlova):
            group_is.add_student(student)
        # Петрова учится в двух группах — связь «многие ко многим»
        group_pr.add_student(petrova)
        for student in (morozov, volkova):
            group_pr.add_student(student)

        group_is.set_curator(petrov)
        group_pr.set_curator(smirnova)

        course_math = center.add_course("Математический анализ", 72, "Пределы, производные, интегралы", petrov)
        course_python = center.add_course("Основы Python", 96, "Синтаксис, ООП, работа с файлами", smirnova)
        course_db = center.add_course("Базы данных", 64, "SQL, проектирование схем", kuznetsova)

        group_is.add_course(course_math)
        group_is.add_course(course_python)
        group_pr.add_course(course_python)
        group_pr.add_course(course_db)

        center.add_lesson("Понедельник", "09:00", "Математический анализ", petrov, group_is, "301")
        center.add_lesson("Понедельник", "11:00", "Основы Python", smirnova, group_is, "204")
        center.add_lesson("Вторник", "10:00", "Основы Python", smirnova, group_pr, "204")
        center.add_lesson("Среда", "09:00", "Базы данных", kuznetsova, group_pr, "112")
        center.add_lesson("Четверг", "12:00", "Математический анализ", petrov, group_is, "301")

        return center
