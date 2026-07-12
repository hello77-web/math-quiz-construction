# -*- coding: utf-8 -*-
"""练习题生成器（策略模式 + 依赖注入）"""
import random
from typing import List, Optional
from ..model.question import Question
from ..model.exercise import Exercise
from ..strategy.operation_strategy import OperationStrategy


class ExerciseGenerator:
    def __init__(self, strategies: List[OperationStrategy]):
        assert len(strategies) > 0, "前置条件失败：strategies列表不能为空"
        self._strategies = strategies

    def generate(self, count: int = 50, strategy_filter: Optional[str] = None) -> Exercise:
        if strategy_filter == 'add':
            active_strategies = [s for s in self._strategies if s.get_operator() == '+']
        elif strategy_filter == 'sub':
            active_strategies = [s for s in self._strategies if s.get_operator() == '-']
        else:
            active_strategies = self._strategies
        assert len(active_strategies) > 0

        questions_set = set()
        max_attempts = count * 10
        attempts = 0
        while len(questions_set) < count and attempts < max_attempts:
            strategy = random.choice(active_strategies)
            question = strategy.generate()
            questions_set.add(question)
            attempts += 1

        questions = list(questions_set)[:count]
        if len(questions) < count:
            while len(questions) < count:
                strategy = random.choice(active_strategies)
                question = strategy.generate()
                if question not in questions:
                    questions.append(question)

        return Exercise(questions)

    @property
    def strategy_names(self) -> List[str]:
        return [s.get_name() for s in self._strategies]
