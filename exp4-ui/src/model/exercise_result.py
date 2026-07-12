# -*- coding: utf-8 -*-
"""实验4：用户交互的软件构造 - 练习结果类"""

from typing import List
from .answer import Answer


class ExerciseResult:
    """练习结果类

    契约：
        前置条件：answers元素必须是Answer类型
        后置条件：score在[0,100]，correct_count + wrong_count == total
    """

    def __init__(self, answers: List[Answer] = None):
        self.answers = answers if answers is not None else []
        self._total = len(self.answers)
        self._correct_count = sum(1 for a in self.answers if a.is_correct)
        self._wrong_count = self._total - self._correct_count

        if self._total > 0:
            self._score = round((self._correct_count / self._total) * 100, 1)
        else:
            self._score = 0.0

        assert 0 <= self._score <= 100
        assert self._correct_count + self._wrong_count == self._total

    @property
    def total(self) -> int:
        return self._total

    @property
    def correct_count(self) -> int:
        return self._correct_count

    @property
    def wrong_count(self) -> int:
        return self._wrong_count

    @property
    def score(self) -> float:
        return self._score

    @property
    def accuracy(self) -> float:
        if self._total > 0:
            return round((self._correct_count / self._total) * 100, 1)
        return 0.0

    @property
    def is_perfect(self) -> bool:
        return self._correct_count == self._total and self._total > 0

    def get_wrong_answers(self) -> List[Answer]:
        return [a for a in self.answers if not a.is_correct]

    def get_grade(self) -> str:
        if self._score >= 90:
            return "优秀"
        elif self._score >= 80:
            return "良好"
        elif self._score >= 70:
            return "中等"
        elif self._score >= 60:
            return "及格"
        else:
            return "不及格"

    def to_dict(self) -> dict:
        return {
            'total': self._total,
            'correct_count': self._correct_count,
            'wrong_count': self._wrong_count,
            'score': self._score,
            'accuracy': self.accuracy,
            'is_perfect': self.is_perfect,
            'grade': self.get_grade(),
            'answers': [a.to_dict() for a in self.answers],
            'wrong_answers': [a.to_dict() for a in self.get_wrong_answers()]
        }
