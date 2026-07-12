# -*- coding: utf-8 -*-
"""实验6：GUI软件构造 - 练习结果类"""

from typing import List
from .answer import Answer


class PracticeResult:
    """练习结果类"""

    def __init__(self, answers: List[Answer] = None):
        self._answers: List[Answer] = answers if answers is not None else []
        self._total = len(self._answers)
        self._correct_count = sum(1 for a in self._answers if a.is_correct)
        self._wrong_count = self._total - self._correct_count
        self._score = self._calc_score()

    def _calc_score(self) -> float:
        if self._total > 0:
            return round((self._correct_count / self._total) * 100, 1)
        return 0.0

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
        return self._score

    @property
    def is_perfect(self) -> bool:
        return self._correct_count == self._total and self._total > 0

    @property
    def answers(self) -> List[Answer]:
        return self._answers

    def get_wrong_answers(self) -> List[Answer]:
        return [a for a in self._answers if not a.is_correct]

    def get_time_list(self) -> List[float]:
        """获取每题用时列表（用于柱状图）"""
        return [a.time_used for a in self._answers]

    def get_grade(self) -> str:
        grade_table = [(90, "优秀"), (80, "良好"), (70, "中等"), (60, "及格")]
        for threshold, grade in grade_table:
            if self._score >= threshold:
                return grade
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
            'answers': [a.to_dict() for a in self._answers],
            'wrong_answers': [a.to_dict() for a in self.get_wrong_answers()],
            'time_list': self.get_time_list()
        }
