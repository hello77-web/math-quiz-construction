# -*- coding: utf-8 -*-
"""实验5：加法运算策略"""

import random
from .operation_strategy import OperationStrategy
from ..model.question import Question


class AdditionStrategy(OperationStrategy):
    """加法策略：生成加法题目，保证结果不超过最大值"""

    def generate(self, min_value: int = 0, max_value: int = 100) -> Question:
        operand1 = random.randint(min_value, max_value)
        # 保证结果不超过max_value
        max_operand2 = max_value - operand1
        if max_operand2 < min_value:
            operand2 = min_value
        else:
            operand2 = random.randint(min_value, max_operand2)
        return Question(operand1, operand2, '+')

    def calculate(self, operand1: int, operand2: int) -> int:
        return operand1 + operand2

    def get_operator(self) -> str:
        return '+'

    def get_name(self) -> str:
        return "加法策略"
