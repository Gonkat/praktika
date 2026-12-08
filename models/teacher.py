"""Преподаватель учебного центра."""

from models.person import IdSequence, Person


class Teacher(Person):
    """Преподаватель: дисциплина, стаж и группы, с которыми он работает."""

    _ids = IdSequence()   # у преподавателей своя нумерация

    def __init__(
        self,
        name: str,
        surname: str,
        age: int,
        subject: str = "",
        experience: int = 0,
        person_id: int | None = None,
    ) -> None:
        super().__init__(name, surname, age, person_id)
        self.subject = subject
        self.experience = experience
        self._groups: list = []

    # ------------------------------------------------------------------
    # свойства
    # ------------------------------------------------------------------
    @property
    def subject(self) -> str:
        return self._subject

    @subject.setter
    def subject(self, value: str) -> None:
        self._subject = (value or "").strip() or "не указана"

    @property
    def experience(self) -> int:
        return self._experience

    @experience.setter
    def experience(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("Стаж должен быть целым числом лет")
        if not 0 <= value <= 60:
            raise ValueError("Стаж должен быть в диапазоне 0–60 лет")
        self._experience = value

    @property
    def groups(self) -> tuple:
        return tuple(self._groups)

    # ------------------------------------------------------------------
    # связь с группами
    # ------------------------------------------------------------------
    def add_group(self, group) -> None:
        if group not in self._groups:
            self._groups.append(group)

    def remove_group(self, group) -> None:
        if group in self._groups:
            self._groups.remove(group)

    # ------------------------------------------------------------------
    # переопределение метода базового класса
    # ------------------------------------------------------------------
    def get_info(self) -> str:
        groups = ", ".join(group.name for group in self._groups) or "нет групп"
        return (
            f"Преподаватель #{self.id}: {self.full_name}, {self.age} лет | "
            f"дисциплина: {self.subject} | стаж: {self.experience} лет | "
            f"группы: {groups}"
        )

    def to_dict(self) -> dict:
        data = super().to_dict()
        data["subject"] = self.subject
        data["experience"] = self.experience
        return data
