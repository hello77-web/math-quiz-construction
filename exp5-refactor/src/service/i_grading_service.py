# -*- coding: utf-8 -*-
"""
实验5：软件重构与交付 - 判题服务接口（重构：提取接口）

重构前：GradingService是具体类，调用方直接依赖具体实现。
重构后：提取IGradingService抽象基类，实现依赖倒置。
"""

from abc import ABC, abstractmethod
from typing import List, Tuple
from ..model.question import Question
from ..model.answer import Answer
from ..model.exercise_result import ExerciseResult


class IGradingService(ABC):
    """判题服务接口（抽象基类）

    重构：提取接口（Extract Interface）
    """

    @abstractmethod
    def grade(self, questions: List[Question], user_answers: List[int]) -> Tuple[ExerciseResult, List[Answer]]:
        """批改用户答案

        参数：
            questions: 题目列表
            user_answers: 用户答案列表

        返回：
            Tuple[ExerciseResult, List[Answer]]: (结果, 答题记录列表)
        """
        pass

    @abstractmethod
    def save_result_to_csv(self, result: ExerciseResult, output_dir: str = 'data') -> str:
        """保存结果到CSV文件

        返回：
            str: 保存的文件路径
        """
        pass
