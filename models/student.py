"""Студент учебного центра."""

from models.person import IdSequence, Person


class Student(Person):
    """Студент: личные данные, специальность, оценки и список групп."""

    MAX_GRADE = 5.0
    _ids = IdSequence()   # у студентов своя нумерация

    def __init__(
        self,
        name: str,
        surname: str,
        age: int,
        speciality: str = "",
        person_id: int | None = None,
        grades: list[float] | None = None,
    ) -> None:
        super().__init__(name, surname, age, person_id)
        self.speciality = speciality
        self._groups: list = []          # группы, в которых состоит студент
        self._grades: list[float] = []   # все выставленные оценки
        self.__average_grade = 0.0       # закрытое свойство (инкапсуляция)
        for grade in grades or []:
            self.add_grade(grade)

    # ------------------------------------------------------------------
    # свойства
    # ------------------------------------------------------------------
    @property
    def speciality(self) -> str:
        return self._speciality

    @speciality.setter
    def speciality(self, value: str) -> None:
        self._speciality = (value or "").strip() or "не указана"

    @property
    def groups(self) -> tuple:
        """Кортеж групп, в которых состоит студент (изменять только через Group)."""
        return tuple(self._groups)

    @property
    def grades(self) -> tuple[float, ...]:
        return tuple(self._grades)

    # ------------------------------------------------------------------
    # инкапсуляция среднего балла
    # ------------------------------------------------------------------
    def get_average_grade(self) -> float:
        """Вернуть средний балл (0.0–5.0)."""
        return self.__average_grade

    def set_average_grade(self, value: float) -> None:
        """Изменить средний балл с проверкой допустимого диапазона."""
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError("Оценка должна быть числом") from None
        if not 0.0 <= value <= self.MAX_GRADE:
            raise ValueError(f"Оценка должна быть в диапазоне 0–{self.MAX_GRADE:g}")
        self.__average_grade = round(value, 2)

    def add_grade(self, value: float) -> float:
        """Добавить оценку и пересчитать средний балл."""
        try:
            value = float(value)
        except (TypeError, ValueError):
            raise ValueError("Оценка должна быть числом") from None
        if not 0.0 <= value <= self.MAX_GRADE:
            raise ValueError(f"Оценка должна быть в диапазоне 0–{self.MAX_GRADE:g}")
        self._grades.append(round(value, 2))
        self.set_average_grade(sum(self._grades) / len(self._grades))
        return self.__average_grade

    def show_grades(self) -> None:
        """Напечатать все оценки студента."""
        if not self._grades:
            print(f"  У студента {self.full_name} пока нет оценок.")
            return
        marks = ", ".join(f"{grade:g}" for grade in self._grades)
        print(f"  Оценки {self.full_name}: {marks} (средний балл {self.get_average_grade():.2f})")

    # ------------------------------------------------------------------
    # связь с группами (вызывается из Group.add_student / remove_student)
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
        groups = ", ".join(group.name for group in self._groups) or "не зачислен(а)"
        return (
            f"Студент #{self.id}: {self.full_name}, {self.age} лет | "
            f"специальность: {self.speciality} | группы: {groups} | "
            f"средний балл: {self.get_average_grade():.2f}"
        )

    def to_dict(self) -> dict:
        data = super().to_dict()
        data["speciality"] = self.speciality
        data["grades"] = list(self._grades)
        return data
