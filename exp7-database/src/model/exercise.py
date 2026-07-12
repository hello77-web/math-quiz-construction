# -*- coding: utf-8 -*-
"""实验7：应用数据库 - 练习题集合类（迭代器模式）"""

from typing import List, Iterator
from .question import Question


class Exercise:
    """练习题集合类，支持迭代器协议"""

    def __init__(self, questions: List[Question] = None, name: str = '', exercise_type: str = 'mixed'):
        self._questions: List[Question] = questions if questions is not None else []
        self._name = name
        self._type = exercise_type
        self._index = 0
        self._id = None

    def add(self, question: Question):
        self._questions.append(question)

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, value):
        self._id = value

    @property
    def name(self) -> str:
        return self._name

    @property
    def type(self) -> str:
        return self._type

    @property
    def count(self) -> int:
        return len(self._questions)

    @property
    def add_count(self) -> int:
        return sum(1 for q in self._questions if q.operator == '+')

    @property
    def sub_count(self) -> int:
        return sum(1 for q in self._questions if q.operator == '-')

    def get_all(self) -> List[Question]:
        return self._questions.copy()

    def get_by_index(self, index: int) -> Question:
        return self._questions[index]

    def to_display_list(self) -> List[dict]:
        return [q.to_dict() for q in self._questions]

    def __iter__(self) -> Iterator[Question]:
        self._index = 0
        return self

    def __next__(self) -> Question:
        if self._index >= len(self._questions):
            raise StopIteration
        question = self._questions[self._index]
        self._index += 1
        return question

    def __len__(self) -> int:
        return len(self._questions)

    def __getitem__(self, index: int) -> Question:
        return self._questions[index]

    def __str__(self) -> str:
        return f"Exercise(总数: {self.count}, 加法: {self.add_count}, 减法: {self.sub_count})"
