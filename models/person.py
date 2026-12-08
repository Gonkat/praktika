"""Базовые сущности учебного центра.

В модуле живёт абстрактный класс Person и вспомогательный класс IdSequence —
независимый счётчик идентификаторов для каждого типа сущностей.
"""

from abc import ABC, abstractmethod


class IdSequence:
    """Счётчик идентификаторов для одного типа объектов."""

    def __init__(self) -> None:
        self._value = 0

    def next(self) -> int:
        """Вернуть следующий свободный идентификатор."""
        self._value += 1
        return self._value

    def sync(self, value: int) -> None:
        """Поднять счётчик до value (после загрузки данных из JSON)."""
        if value > self._value:
            self._value = value


class Person(ABC):
    """Общая информация об участнике учебного процесса.

    Наследники: Student, Teacher.
    """

    MIN_AGE = 14
    MAX_AGE = 100

    _ids = IdSequence()

    def __init__(self, name: str, surname: str, age: int, person_id: int | None = None) -> None:
        self.name = name
        self.surname = surname
        self.age = age
        self.id = person_id if person_id is not None else type(self)._ids.next()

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
            raise ValueError("Имя не может быть пустым")
        self._name = value

    @property
    def surname(self) -> str:
        return self._surname

    @surname.setter
    def surname(self, value: str) -> None:
        value = (value or "").strip()
        if not value:
            raise ValueError("Фамилия не может быть пустой")
        self._surname = value

    @property
    def age(self) -> int:
        return self._age

    @age.setter
    def age(self, value: int) -> None:
        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("Возраст должен быть целым числом")
        if not self.MIN_AGE <= value <= self.MAX_AGE:
            raise ValueError(f"Возраст должен быть в диапазоне {self.MIN_AGE}–{self.MAX_AGE}")
        self._age = value

    @property
    def full_name(self) -> str:
        return f"{self.surname} {self.name}"

    # ------------------------------------------------------------------
    # поведение
    # ------------------------------------------------------------------
    @abstractmethod
    def get_info(self) -> str:
        """Краткое описание человека. Переопределяется в наследниках."""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "surname": self.surname,
            "age": self.age,
        }

    def __str__(self) -> str:
        return f"{type(self).__name__} #{self.id} ({self.full_name})"

    def __repr__(self) -> str:
        return f"<{type(self).__name__} id={self.id} {self.full_name}>"

    def __eq__(self, other: object) -> bool:
        return (
            isinstance(other, Person)
            and type(self) is type(other)
            and self.id == other.id
        )

    def __hash__(self) -> int:
        return hash((type(self).__name__, self.id))
