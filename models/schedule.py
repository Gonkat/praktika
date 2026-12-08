"""Занятие в расписании учебного центра (дополнительное задание)."""

from models.person import IdSequence

WEEKDAYS = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота"]


class Schedule:
    """Одно занятие: день недели, время, предмет, преподаватель, группа, кабинет."""

    _ids = IdSequence()

    def __init__(
        self,
        weekday: str,
        time: str,
        subject: str,
        teacher=None,
        group=None,
        room: str = "",
        lesson_id: int | None = None,
    ) -> None:
        self.weekday = weekday
        self.time = time
        self.subject = subject
        self.teacher = teacher
        self.group = group
        self.room = room
        self.id = lesson_id if lesson_id is not None else Schedule._ids.next()

    # ------------------------------------------------------------------
    # свойства с проверкой
    # ------------------------------------------------------------------
    @property
    def weekday(self) -> str:
        return self._weekday

    @weekday.setter
    def weekday(self, value: str) -> None:
        value = (value or "").strip().capitalize()
        for day in WEEKDAYS:
            if day.lower() == value.lower():
                self._weekday = day
                return
        raise ValueError(f"Неизвестный день недели: {value!r}. Допустимо: {', '.join(WEEKDAYS)}")

    @property
    def time(self) -> str:
        return self._time

    @time.setter
    def time(self, value: str) -> None:
        value = (value or "").strip()
        hours, _, minutes = value.partition(":")
        if not (hours.isdigit() and minutes.isdigit() and len(minutes) == 2):
            raise ValueError("Время должно быть в формате ЧЧ:ММ, например 09:30")
        hour, minute = int(hours), int(minutes)
        if not (0 <= hour <= 23 and 0 <= minute < 60):
            raise ValueError("Некорректное время занятия")
        self._time = f"{hour:02d}:{minute:02d}"

    @property
    def subject(self) -> str:
        return self._subject

    @subject.setter
    def subject(self, value: str) -> None:
        value = (value or "").strip()
        if not value:
            raise ValueError("Название предмета не может быть пустым")
        self._subject = value

    @property
    def room(self) -> str:
        return self._room

    @room.setter
    def room(self, value: str) -> None:
        self._room = (value or "").strip() or "не указан"

    # ------------------------------------------------------------------
    # поведение
    # ------------------------------------------------------------------
    def get_info(self) -> str:
        teacher = self.teacher.full_name if self.teacher else "преподаватель не указан"
        group = self.group.name if self.group else "группа не указана"
        return (
            f"{self.weekday}, {self.time} | {self.subject} | "
            f"{teacher} | {group} | каб. {self.room}"
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "weekday": self.weekday,
            "time": self.time,
            "subject": self.subject,
            "teacher_id": self.teacher.id if self.teacher else None,
            "group_id": self.group.id if self.group else None,
            "room": self.room,
        }

    def __str__(self) -> str:
        return f"{self.weekday} {self.time} — {self.subject}"

    def __repr__(self) -> str:
        return f"<Schedule {self.weekday} {self.time} {self.subject!r}>"
