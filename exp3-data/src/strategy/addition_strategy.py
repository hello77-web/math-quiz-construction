# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - 加法策略

生成100以内加法题，确保和不超过100。
"""

import random
from .operation_strategy import OperationStrategy
from ..model.question import Question


class AdditionStrategy(OperationStrategy):
    """
    加法运算策略

    约束条件：操作数1 + 操作数2 ≤ 100
    """

    def generate(self) -> Question:
        """生成一道加法口算题"""
        operand1 = random.randint(0, 100)
        max_operand2 = 100 - operand1
        operand2 = random.randint(0, max_operand2)
        return Question(operand1, operand2, '+')

    def get_operator(self) -> str:
        return '+'

    def get_name(self) -> str:
        return "加法策略"
