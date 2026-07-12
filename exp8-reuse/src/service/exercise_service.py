# -*- coding: utf-8 -*-
"""
实验8：基于复用的软件构造 - 练习题服务

复用实验7的策略模式生成练习题。
"""

import random
from typing import List
from ..model.exercise import Exercise
from ..model.question import Question
from ..strategy.operation_strategy import OperationStrategy
from ..strategy.addition_strategy import AdditionStrategy
from ..strategy.subtraction_strategy import SubtractionStrategy


class ExerciseService:
    """练习题服务"""

    TYPE_MAP = {
        'addition': [AdditionStrategy()],
        'subtraction': [SubtractionStrategy()],
        'mixed': [AdditionStrategy(), SubtractionStrategy()],
    }

    TYPE_NAMES = {
        'addition': '加法练习',
        'subtraction': '减法练习',
        'mixed': '加减混合练习',
    }

    def generate_exercise(self, count: int = 10, exercise_type: str = 'mixed',
                          min_value: int = 0, max_value: int = 100) -> Exercise:
        """生成练习题"""
        strategies = self.TYPE_MAP.get(exercise_type, self.TYPE_MAP['mixed'])
        questions = self._generate_questions(strategies, count, min_value, max_value)
        return Exercise(questions, exercise_type=exercise_type)

    def _generate_questions(self, strategies: List[OperationStrategy],
                            count: int, min_val: int, max_val: int) -> List[Question]:
        """用策略模式生成不重复的题目"""
        questions_set = set()
        questions = []
        max_attempts = count * 10
        attempts = 0

        while len(questions) < count and attempts < max_attempts:
            strategy = random.choice(strategies)
            question = strategy.generate(min_val, max_val)
            if question not in questions_set:
                questions.append(question)
                questions_set.add(question)
            attempts += 1

        return questions[:count]

    def get_available_types(self) -> list:
        """获取所有可用的练习类型"""
        return [
            {'value': k, 'name': v}
            for k, v in self.TYPE_NAMES.items()
        ]

    def get_type_name(self, type_value: str) -> str:
        """获取类型的显示名称"""
        return self.TYPE_NAMES.get(type_value, '未知类型')
