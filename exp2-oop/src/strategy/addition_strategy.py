# -*- coding: utf-8 -*-
"""
实验2：面向对象的软件构造 - 加法策略

本模块实现了加法运算的具体策略。
继承自OperationStrategy抽象基类。

设计原则：
    单一职责原则（SRP）：
        - 只负责生成加法题
    里氏代换原则（LSP）：
        - 可以替换OperationStrategy基类使用
    开放封闭原则（OCP）：
        - 对扩展开放：可以通过继承添加新约束
        - 对修改封闭：现有代码不需要修改
"""

import random
from .operation_strategy import OperationStrategy
from ..model.question import Question


class AdditionStrategy(OperationStrategy):
    """
    加法运算策略

    生成100以内的加法题，确保和不超过100。

    约束条件：
        操作数1 范围 [0, 100]
        操作数2 范围 [0, 100 - 操作数1]
        即：操作数1 + 操作数2 ≤ 100
    """

    def generate(self) -> Question:
        """
        生成一道加法口算题。

        算法：
            1. 随机生成操作数1，范围 [0, 100]
            2. 根据操作数1计算操作数2的最大值：100 - 操作数1
            3. 随机生成操作数2，范围 [0, 最大值]
            4. 这样确保和 ≤ 100

        返回：
            Question: 加法口算题对象
        """
        operand1 = random.randint(0, 100)
        # 操作数2的最大值不能使总和超过100
        max_operand2 = 100 - operand1
        operand2 = random.randint(0, max_operand2)

        return Question(operand1, operand2, '+')

    def get_operator(self) -> str:
        return '+'

    def get_name(self) -> str:
        return "加法策略"
