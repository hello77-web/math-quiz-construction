# -*- coding: utf-8 -*-
"""实验5：软件重构与交付 - 练习结果类"""

from typing import List
from .answer import Answer


class ExerciseResult:
    """练习结果类

    契约：
        前置条件：answers元素必须是Answer类型
        后置条件：score在[0,100]，correct_count + wrong_count == total
    """

    def __init__(self, answers: List[Answer] = None):
        self._answers: List[Answer] = answers if answers is not None else []
        self._total = len(self._answers)
        self._correct_count = sum(1 for a in self._answers if a.is_correct)
        self._wrong_count = self._total - self._correct_count
        self._score = self._calculate_score()

        # 后置条件检查
        assert 0 <= self._score <= 100
        assert self._correct_count + self._wrong_count == self._total

    def _calculate_score(self) -> float:
        """重构：提取方法——计算得分"""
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

    def get_grade(self) -> str:
        """重构：以查表替代多分支if-else"""
        grade_table = [
            (90, "优秀"),
            (80, "良好"),
            (70, "中等"),
            (60, "及格"),
        ]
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
            'wrong_answers': [a.to_dict() for a in self.get_wrong_answers()]
        }
