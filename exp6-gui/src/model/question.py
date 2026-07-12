# -*- coding: utf-8 -*-
"""实验6：GUI软件构造 - 题目类"""

class Question:
    """口算题类"""

    def __init__(self, operand1: int, operand2: int, operator: str):
        assert isinstance(operand1, int) and operand1 >= 0
        assert isinstance(operand2, int) and operand2 >= 0
        assert operator in ('+', '-')

        self._operand1 = operand1
        self._operand2 = operand2
        self._operator = operator
        # 以多态替代条件：通过枚举获取策略计算
        self._answer = self._calculate()

    def _calculate(self) -> int:
        # 延迟导入避免循环依赖
        from ..strategy.operation_type import OperationType
        op_type = OperationType.from_operator(self._operator)
        return op_type.strategy.calculate(self._operand1, self._operand2)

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
        return self._operand1 == other._operand1 and self._operand2 == other._operand2

    def __hash__(self) -> int:
        if self._operator == '+':
            a, b = min(self._operand1, self._operand2), max(self._operand1, self._operand2)
            return hash((a, b, '+'))
        return hash((self._operand1, self._operand2, '-'))
