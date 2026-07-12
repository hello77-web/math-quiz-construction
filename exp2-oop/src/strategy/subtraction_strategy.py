# -*- coding: utf-8 -*-
"""
实验2：面向对象的软件构造 - 减法策略

本模块实现了减法运算的具体策略。
继承自OperationStrategy抽象基类。

设计原则：
    单一职责原则（SRP）：
        - 只负责生成减法题
    里氏代换原则（LSP）：
        - 可以替换OperationStrategy基类使用
"""

import random
from .operation_strategy import OperationStrategy
from ..model.question import Question


class SubtractionStrategy(OperationStrategy):
    """
    减法运算策略

    生成100以内的减法题，确保差不小于0。

    约束条件：
        被减数 范围 [0, 100]
        减数 范围 [0, 被减数]
        即：被减数 - 减数 ≥ 0
    """

    def generate(self) -> Question:
        """
        生成一道减法口算题。

        算法：
            1. 随机生成被减数（操作数1），范围 [0, 100]
            2. 随机生成减数（操作数2），范围 [0, 被减数]
            3. 这样确保差 ≥ 0

        返回：
            Question: 减法口算题对象
        """
        operand1 = random.randint(0, 100)
        operand2 = random.randint(0, operand1)

        return Question(operand1, operand2, '-')

    def get_operator(self) -> str:
        return '-'

    def get_name(self) -> str:
        return "减法策略"
