# -*- coding: utf-8 -*-
"""减法运算策略"""
import random
from .operation_strategy import OperationStrategy
from ..model.question import Question


class SubtractionStrategy(OperationStrategy):
    def generate(self) -> Question:
        operand1 = random.randint(0, 100)
        operand2 = random.randint(0, operand1)
        return Question(operand1, operand2, '-')

    def get_operator(self) -> str:
        return '-'

    def get_name(self) -> str:
        return "减法策略"
