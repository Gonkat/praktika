"""Объектная модель учебного центра.

Модули пакета:
    person    — базовый класс Person;
    student   — студент;
    teacher   — преподаватель;
    group     — учебная группа;
    course    — учебный курс;
    schedule  — занятие в расписании;
    center    — учебный центр (фасад + JSON).
"""

from models.person import Person
from models.student import Student
from models.teacher import Teacher
from models.group import Group
from models.course import Course
from models.schedule import Schedule
from models.center import StudyCenter

__all__ = [
    "Person",
    "Student",
    "Teacher",
    "Group",
    "Course",
    "Schedule",
    "StudyCenter",
]
