# -*- coding: utf-8 -*-
"""加法运算策略"""
import random
from .operation_strategy import OperationStrategy
from ..model.question import Question


class AdditionStrategy(OperationStrategy):
    def generate(self) -> Question:
        operand1 = random.randint(0, 100)
        max_operand2 = 100 - operand1
        operand2 = random.randint(0, max_operand2)
        return Question(operand1, operand2, '+')

    def get_operator(self) -> str:
        return '+'

    def get_name(self) -> str:
        return "加法策略"
