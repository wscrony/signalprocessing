"""The text, lab and problems in a topic travel together to the app and workbook."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from sp.quiz import Question


@dataclass(frozen=True)
class Topic:
    title: str
    idea: str
    theory: str
    formula: str
    symbols: dict[str, str]
    steps: tuple[str, ...]
    example: str
    lab_title: str
    lab: Callable[[], None]
    tasks: tuple[str, ...]
    check: Question


@dataclass(frozen=True)
class Lesson:
    number: int
    title: str
    lead: str
    topics: tuple[Topic, ...]
    questions: tuple[Question, ...]
    summary: tuple[str, ...]
    references: tuple[tuple[str, str], ...]

    @property
    def problems(self) -> tuple[Question, ...]:
        return tuple(t.check for t in self.topics) + self.questions
