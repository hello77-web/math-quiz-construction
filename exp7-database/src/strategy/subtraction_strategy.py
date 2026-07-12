# -*- coding: utf-8 -*-
"""实验7：应用数据库 - 减法运算策略"""

import random
from .operation_strategy import OperationStrategy
from ..model.question import Question


class SubtractionStrategy(OperationStrategy):
    """减法策略：生成减法题目，保证结果非负"""

    def generate(self, min_value: int = 0, max_value: int = 100) -> Question:
        operand1 = random.randint(min_value, max_value)
        # 保证结果非负：operand2 <= operand1
        if operand1 < min_value:
            operand2 = min_value
        else:
            operand2 = random.randint(min_value, max(operand1, min_value))
        return Question(operand1, operand2, '-')

    def calculate(self, operand1: int, operand2: int) -> int:
        return operand1 - operand2

    def get_operator(self) -> str:
        return '-'

    def get_name(self) -> str:
        return "减法策略"
