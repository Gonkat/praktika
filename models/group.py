"""Учебная группа."""

from models.person import IdSequence
from models.schedule import WEEKDAYS, Schedule

WEEKDAY_ORDER = {day: index for index, day in enumerate(WEEKDAYS)}


class Group:
    """Учебная группа: студенты, куратор, курсы и расписание занятий."""

    _ids = IdSequence()

    def __init__(self, name: str, speciality: str = "", group_id: int | None = None) -> None:
        self.name = name
        self.speciality = speciality
        self.id = group_id if group_id is not None else Group._ids.next()
        self._students: list = []
        self._courses: list = []
        self._curator = None            # преподаватель-куратор группы
        self._schedule: list[Schedule] = []

    # ------------------------------------------------------------------
    # свойства
    # ------------------------------------------------------------------
    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        value = (value or "").strip()
        if not value:
            raise ValueError("Название группы не может быть пустым")
        self._name = value

    @property
    def speciality(self) -> str:
        return self._speciality

    @speciality.setter
    def speciality(self, value: str) -> None:
        self._speciality = (value or "").strip() or "не указана"

    @property
    def students(self) -> list:
        return list(self._students)

    @property
    def courses(self) -> list:
        return list(self._courses)

    @property
    def curator(self):
        return self._curator

    @property
    def schedule(self) -> list[Schedule]:
        return self.sorted_schedule()

    # ------------------------------------------------------------------
    # работа со студентами
    # ------------------------------------------------------------------
    def add_student(self, student) -> bool:
        """Добавить студента в группу. False — если он уже в группе."""
        if student in self._students:
            return False
        self._students.append(student)
        student.add_group(self)
        return True

    def remove_student(self, student) -> bool:
        """Удалить студента из группы (принимает объект или id). False — если не найден."""
        if isinstance(student, int):
            student = self.get_student(student)
        if student is None or student not in self._students:
            return False
        self._students.remove(student)
        student.remove_group(self)
        return True

    def get_student(self, student_id: int):
        """Найти студента группы по id."""
        for student in self._students:
            if student.id == student_id:
                return student
        return None

    def find_student(self, query: str) -> list:
        """Найти студентов по id, имени или фамилии (без учёта регистра)."""
        query = str(query).strip().lower()
        if not query:
            return []
        result = []
        for student in self._students:
            if (
                str(student.id) == query
                or query in student.full_name.lower()
                or query in student.speciality.lower()
            ):
                result.append(student)
        return result

    def count_students(self) -> int:
        return len(self._students)

    def average_grade(self) -> float:
        """Средний балл по группе."""
        if not self._students:
            return 0.0
        total = sum(student.get_average_grade() for student in self._students)
        return round(total / len(self._students), 2)

    def show_students(self) -> list:
        """Напечатать список студентов группы и вернуть его."""
        if not self._students:
            print(f"  В группе {self.name} нет студентов.")
            return []
        print(f"  Студенты группы {self.name} ({len(self._students)}):")
        print(f"  {'ID':>4}  {'ФИО':<24} {'Возраст':>7}  {'Средний балл':>12}")
        print("  " + "-" * 54)
        for student in self._students:
            print(
                f"  {student.id:>4}  {student.full_name:<24} "
                f"{student.age:>7}  {student.get_average_grade():>12.2f}"
            )
        return self.students

    # ------------------------------------------------------------------
    # куратор и курсы
    # ------------------------------------------------------------------
    def set_curator(self, teacher) -> None:
        """Назначить куратора группы."""
        if self._curator is not None and self._curator is not teacher:
            self._curator.remove_group(self)
        self._curator = teacher
        if teacher is not None:
            teacher.add_group(self)

    def add_course(self, course) -> bool:
        """Закрепить курс за группой."""
        if course in self._courses:
            return False
        self._courses.append(course)
        if self not in course.groups:
            course._groups.append(self)
        if course.teacher is not None:
            course.teacher.add_group(self)
        return True

    def remove_course(self, course) -> bool:
        if course not in self._courses:
            return False
        self._courses.remove(course)
        if self in course.groups:
            course._groups.remove(self)
        return True

    # ------------------------------------------------------------------
    # расписание
    # ------------------------------------------------------------------
    def add_lesson(self, lesson: Schedule) -> None:
        """Добавить занятие в расписание группы."""
        if lesson.group is not None and lesson.group is not self:
            raise ValueError("Занятие относится к другой группе")
        lesson.group = self
        self._schedule.append(lesson)

    def sorted_schedule(self, weekday: str | None = None) -> list[Schedule]:
        """Расписание, отсортированное по дню недели и времени."""
        lessons = self._schedule
        if weekday:
            lessons = [lesson for lesson in lessons if lesson.weekday.lower() == weekday.strip().lower()]
        return sorted(lessons, key=lambda lesson: (WEEKDAY_ORDER[lesson.weekday], lesson.time))

    def show_schedule(self, weekday: str | None = None) -> None:
        """Напечатать расписание группы (можно отфильтровать по дню недели)."""
        lessons = self.sorted_schedule(weekday)
        title = f"Расписание группы {self.name}"
        if weekday:
            title += f" на {weekday}"
        if not lessons:
            print(f"  {title}: занятий нет.")
            return
        print(f"  {title}:")
        for lesson in lessons:
            print(f"    {lesson.get_info()}")

    # ------------------------------------------------------------------
    # статистика
    # ------------------------------------------------------------------
    def get_statistics(self) -> dict:
        """Собрать статистику группы."""
        best = max(self._students, key=lambda student: student.get_average_grade(), default=None)
        return {
            "Группа": self.name,
            "Специальность": self.speciality,
            "Куратор": self._curator.full_name if self._curator else "не назначен",
            "Студентов": self.count_students(),
            "Средний балл": self.average_grade(),
            "Лучший студент": (
                f"{best.full_name} ({best.get_average_grade():.2f})" if best else "—"
            ),
            "Курсов": len(self._courses),
            "Занятий в расписании": len(self._schedule),
        }

    def get_info(self) -> str:
        return (
            f"Группа #{self.id}: {self.name} | специальность: {self.speciality} | "
            f"студентов: {self.count_students()} | средний балл: {self.average_grade():.2f}"
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "speciality": self.speciality,
            "curator_id": self._curator.id if self._curator else None,
            "student_ids": [student.id for student in self._students],
            "course_ids": [course.id for course in self._courses],
        }

    def __str__(self) -> str:
        return f"Группа {self.name} (#{self.id})"

    def __repr__(self) -> str:
        return f"<Group id={self.id} name={self.name!r} students={len(self._students)}>"
