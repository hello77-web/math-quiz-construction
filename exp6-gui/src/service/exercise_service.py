# -*- coding: utf-8 -*-
"""实验6：GUI软件构造 - 练习题服务"""

import random
from typing import List
from ..model.exercise import Exercise
from ..model.question import Question
from ..strategy.operation_type import OperationType
from ..strategy.operation_strategy import OperationStrategy


class ExerciseService:
    """练习题服务"""

    def generate_exercise(self, count: int = 10, op_type: OperationType = OperationType.MIXED,
                          min_val: int = 0, max_val: int = 100) -> Exercise:
        """生成练习题"""
        assert 1 <= count <= 200
        strategies = op_type.strategies
        questions = self._generate_unique(strategies, count, min_val, max_val)
        return Exercise(questions)

    def _generate_unique(self, strategies: List[OperationStrategy],
                         count: int, min_val: int, max_val: int) -> List[Question]:
        """生成不重复的题目"""
        questions_set = set()
        max_attempts = count * 10
        attempts = 0

        while len(questions_set) < count and attempts < max_attempts:
            strategy = random.choice(strategies)
            question = strategy.generate(min_val, max_val)
            questions_set.add(question)
            attempts += 1

        questions = list(questions_set)
        while len(questions) < count:
            strategy = random.choice(strategies)
            question = strategy.generate(min_val, max_val)
            if question not in questions_set:
                questions.append(question)
                questions_set.add(question)

        return questions[:count]

    def get_available_types(self) -> list:
        return OperationType.get_all_types()
