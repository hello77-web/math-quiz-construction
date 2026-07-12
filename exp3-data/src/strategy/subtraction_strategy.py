# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - 减法策略

生成100以内减法题，确保差不小于0。
"""

import random
from .operation_strategy import OperationStrategy
from ..model.question import Question


class SubtractionStrategy(OperationStrategy):
    """
    减法运算策略

    约束条件：被减数 - 减数 ≥ 0
    """

    def generate(self) -> Question:
        """生成一道减法口算题"""
        operand1 = random.randint(0, 100)
        operand2 = random.randint(0, operand1)
        return Question(operand1, operand2, '-')

    def get_operator(self) -> str:
        return '-'

    def get_name(self) -> str:
        return "减法策略"
