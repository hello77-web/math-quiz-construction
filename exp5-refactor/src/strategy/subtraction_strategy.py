# -*- coding: utf-8 -*-
"""实验5：减法运算策略"""

import random
from .operation_strategy import OperationStrategy
from ..model.question import Question


class SubtractionStrategy(OperationStrategy):
    """减法策略：生成减法题目，保证结果非负"""

    def generate(self, min_value: int = 0, max_value: int = 100) -> Question:
        operand1 = random.randint(min_value, max_value)
        # 保证结果非负
        operand2 = random.randint(min_value, operand1)
        return Question(operand1, operand2, '-')

    def calculate(self, operand1: int, operand2: int) -> int:
        return operand1 - operand2

    def get_operator(self) -> str:
        return '-'

    def get_name(self) -> str:
        return "减法策略"
