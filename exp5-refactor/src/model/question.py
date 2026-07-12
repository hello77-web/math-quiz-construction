# -*- coding: utf-8 -*-
"""
实验5：软件重构与交付 - 题目类

重构说明：
    - 保持原有的契约式编程
    - calculate方法委托给策略对象（以多态替代条件）
    - 去除if-else分支，通过OperationType枚举获取策略
"""

class Question:
    """口算题类

    契约：
        前置条件：operand1 >= 0, operand2 >= 0, operator in ('+', '-')
        后置条件：answer属性计算结果正确
    """

    def __init__(self, operand1: int, operand2: int, operator: str):
        # 契约式编程：前置条件检查
        assert isinstance(operand1, int) and operand1 >= 0, \
            "前置条件失败：operand1必须是 >=0 的整数"
        assert isinstance(operand2, int) and operand2 >= 0, \
            "前置条件失败：operand2必须是 >=0 的整数"
        assert operator in ('+', '-'), \
            f"前置条件失败：operator必须是'+'或'-'，得到'{operator}'"

        self._operand1 = operand1
        self._operand2 = operand2
        self._operator = operator

        # 重构：以多态替代条件——通过枚举获取策略计算答案
        self._answer = self._calculate()

        # 后置条件检查
        assert isinstance(self._answer, int)

    def _calculate(self) -> int:
        """重构：通过OperationType枚举获取策略，以多态替代if-else"""
        # 延迟导入避免循环依赖
        from ..strategy.operation_type import OperationType
        op_type = OperationType.from_operator(self._operator)
        strategy = op_type.strategies[0]
        return strategy.calculate(self._operand1, self._operand2)

    @property
    def operand1(self) -> int:
        return self._operand1

    @property
    def operand2(self) -> int:
        return self._operand2

    @property
    def operator(self) -> str:
        return self._operator

    @property
    def answer(self) -> int:
        return self._answer

    def to_dict(self) -> dict:
        return {
            'operand1': self._operand1,
            'operand2': self._operand2,
            'operator': self._operator,
            'answer': self._answer,
            'display': f"{self._operand1} {self._operator} {self._operand2} = "
        }

    def __str__(self) -> str:
        return f"{self._operand1} {self._operator} {self._operand2} = {self._answer}"

    def __repr__(self) -> str:
        return f"Question({self._operand1}, {self._operand2}, '{self._operator}')"

    def __eq__(self, other) -> bool:
        if not isinstance(other, Question):
            return False
        if self._operator != other._operator:
            return False
        if self._operator == '+':
            return ((self._operand1 == other._operand1 and self._operand2 == other._operand2) or
                    (self._operand1 == other._operand2 and self._operand2 == other._operand1))
        else:
            return self._operand1 == other._operand1 and self._operand2 == other._operand2

    def __hash__(self) -> int:
        if self._operator == '+':
            a, b = min(self._operand1, self._operand2), max(self._operand1, self._operand2)
            return hash((a, b, '+'))
        else:
            return hash((self._operand1, self._operand2, '-'))
