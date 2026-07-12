# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - 练习结果类

本模块定义了ExerciseResult类，用于封装一整次练习的评分结果。

数据建模：
    ExerciseResult包含多个Answer对象，并提供评分统计功能。

契约式编程：
    前置条件：answers列表中的元素必须是Answer类型
    后置条件：score在0到100之间，total == len(answers)
"""

from typing import List
from .answer import Answer


class ExerciseResult:
    """
    练习结果类

    封装一次练习的完整结果，包括所有答题记录和评分统计。

    属性：
        answers (List[Answer]): 所有答题记录
        _score (float): 得分（百分制）
        _total (int): 总题数
        _correct_count (int): 正确数
        _wrong_count (int): 错误数

    契约：
        前置条件：
            - answers 列表中的元素必须是 Answer 类型
        后置条件：
            - score 取值范围 [0, 100]
            - total == len(answers)
            - correct_count + wrong_count == total
    """

    def __init__(self, answers: List[Answer] = None):
        """
        创建练习结果。

        前置条件（契约）：
            - answers 中的每个元素必须是 Answer 类型

        参数：
            answers: Answer对象列表
        """
        self.answers = answers if answers is not None else []

        # 计算统计数据
        self._total = len(self.answers)
        self._correct_count = sum(1 for a in self.answers if a.is_correct)
        self._wrong_count = self._total - self._correct_count

        # 计算得分（百分制）
        if self._total > 0:
            self._score = round((self._correct_count / self._total) * 100, 1)
        else:
            self._score = 0.0

        # 后置条件检查
        assert 0 <= self._score <= 100, \
            f"后置条件失败：score应在[0,100]范围，实际值: {self._score}"
        assert self._total == len(self.answers), \
            f"后置条件失败：total应该等于answers长度"
        assert self._correct_count + self._wrong_count == self._total, \
            f"后置条件失败：正确+错误应等于总数"

    @property
    def total(self) -> int:
        """总题数"""
        return self._total

    @property
    def correct_count(self) -> int:
        """正确数量"""
        return self._correct_count

    @property
    def wrong_count(self) -> int:
        """错误数量"""
        return self._wrong_count

    @property
    def score(self) -> float:
        """得分（百分制）"""
        return self._score

    @property
    def accuracy(self) -> float:
        """正确率"""
        if self._total > 0:
            return round((self._correct_count / self._total) * 100, 1)
        return 0.0

    @property
    def is_perfect(self) -> bool:
        """是否全对"""
        return self._correct_count == self._total and self._total > 0

    def get_wrong_answers(self) -> List[Answer]:
        """获取所有答错的题目"""
        return [a for a in self.answers if not a.is_correct]

    def get_correct_answers(self) -> List[Answer]:
        """获取所有答对的题目"""
        return [a for a in self.answers if a.is_correct]

    def to_dict(self) -> dict:
        """转换为字典（用于JSON序列化）"""
        return {
            'total': self._total,
            'correct_count': self._correct_count,
            'wrong_count': self._wrong_count,
            'score': self._score,
            'accuracy': self.accuracy,
            'is_perfect': self.is_perfect,
            'answers': [a.to_dict() for a in self.answers],
            'wrong_answers': [a.to_dict() for a in self.get_wrong_answers()]
        }

    def get_grade(self) -> str:
        """获取等级评定"""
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

    def __str__(self) -> str:
        return (f"ExerciseResult(总分: {self._score}, "
                f"正确: {self._correct_count}/{self._total}, "
                f"等级: {self.get_grade()})")

    def __repr__(self) -> str:
        return str(self)
