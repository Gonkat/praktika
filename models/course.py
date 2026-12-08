"""Учебный курс."""

from models.person import IdSequence


class Course:
    """Курс: название, количество часов, преподаватель и учебные группы."""

    MIN_HOURS = 1
    MAX_HOURS = 1000
    _ids = IdSequence()

    def __init__(
        self,
        title: str,
        hours: int,
        description: str = "",
        teacher=None,
        course_id: int | None = None,
    ) -> None:
        self.title = title
        self.hours = hours
        self.description = description
        self.id = course_id if course_id is not None else Course._ids.next()
        self._teacher = teacher
        self._groups: list = []

    # ------------------------------------------------------------------
    # свойства
    # ------------------------------------------------------------------
    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, value: str) -> None:
        value = (value or "").strip()
        if not value:
            raise ValueError("Название курса не может быть пустым")
        self._title = value

    @property
    def hours(self) -> int:
        return self._hours

    @hours.setter
    def hours(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("Количество часов должно быть целым числом")
        if not self.MIN_HOURS <= value <= self.MAX_HOURS:
            raise ValueError(f"Количество часов должно быть в диапазоне {self.MIN_HOURS}–{self.MAX_HOURS}")
        self._hours = value

    @property
    def description(self) -> str:
        return self._description

    @description.setter
    def description(self, value: str) -> None:
        self._description = (value or "").strip()

    @property
    def teacher(self):
        return self._teacher

    @property
    def groups(self) -> list:
        return list(self._groups)

    # ------------------------------------------------------------------
    # поведение
    # ------------------------------------------------------------------
    def set_teacher(self, teacher) -> None:
        """Назначить преподавателя курса и связать его с группами курса."""
        self._teacher = teacher
        if teacher is not None:
            for group in self._groups:
                teacher.add_group(group)

    def add_group(self, group) -> bool:
        """Закрепить курс за группой. False — если группа уже закреплена."""
        if group in self._groups:
            return False
        group.add_course(self)          # Group сам добавит курс в свой список
        if self._teacher is not None:
            self._teacher.add_group(group)
        return True

    def remove_group(self, group) -> bool:
        if group not in self._groups:
            return False
        self._groups.remove(group)
        group.remove_course(self)
        return True

    def show_groups(self) -> None:
        """Напечатать группы, закреплённые за курсом."""
        if not self._groups:
            print(f"  За курсом «{self.title}» не закреплено ни одной группы.")
            return
        print(f"  Группы курса «{self.title}»:")
        for group in self._groups:
            print(f"    • {group.name} ({group.count_students()} студ.)")

    def get_info(self) -> str:
        teacher = self._teacher.full_name if self._teacher else "не назначен"
        groups = ", ".join(group.name for group in self._groups) or "нет"
        return (
            f"Курс #{self.id}: {self.title} | часов: {self.hours} | "
            f"преподаватель: {teacher} | группы: {groups}"
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "hours": self.hours,
            "description": self.description,
            "teacher_id": self._teacher.id if self._teacher else None,
            "group_ids": [group.id for group in self._groups],
        }

    def __str__(self) -> str:
        return f"Курс «{self.title}» ({self.hours} ч.)"

    def __repr__(self) -> str:
        return f"<Course id={self.id} title={self.title!r} hours={self.hours}>"
