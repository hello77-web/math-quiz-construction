# -*- coding: utf-8 -*-
"""实验4：练习题服务（表驱动编程）"""

from typing import List, Dict
from ..model.exercise import Exercise
from ..strategy.addition_strategy import AdditionStrategy
from ..strategy.subtraction_strategy import SubtractionStrategy
from ..strategy.operation_strategy import OperationStrategy
from ..generator.exercise_generator import ExerciseGenerator


class ExerciseService:
    """练习题服务，使用表驱动编程映射类型到策略"""

    OPERATION_TABLE: Dict[str, List[str]] = {
        'add': ['+'],
        'sub': ['-'],
        'mix': ['+', '-'],
    }

    TYPE_NAME_TABLE: Dict[str, str] = {
        'add': '加法练习',
        'sub': '减法练习',
        'mix': '加减混合练习',
    }

    def __init__(self):
        self._addition_strategy = AdditionStrategy()
        self._subtraction_strategy = SubtractionStrategy()
        self._strategy_map: Dict[str, OperationStrategy] = {
            '+': self._addition_strategy,
            '-': self._subtraction_strategy,
        }

    def generate_exercise(self, count: int = 50, exercise_type: str = 'mix') -> Exercise:
        assert 1 <= count <= 200
        assert exercise_type in self.OPERATION_TABLE

        strategy_keys = self.OPERATION_TABLE[exercise_type]
        strategies = [self._strategy_map[key] for key in strategy_keys]
        generator = ExerciseGenerator(strategies)
        exercise = generator.generate(count=count)
        assert exercise.count == count
        return exercise

    def get_type_name(self, exercise_type: str) -> str:
        return self.TYPE_NAME_TABLE.get(exercise_type, '未知类型')

    def get_available_types(self) -> List[Dict[str, str]]:
        return [{'value': key, 'name': name} for key, name in self.TYPE_NAME_TABLE.items()]
