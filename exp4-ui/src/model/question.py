# -*- coding: utf-8 -*-
"""
实验4：用户交互的软件构造 - 题目类

封装一道口算题的数据和行为。
契约式编程：前置/后置条件检查。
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
            f"前置条件失败：operand1必须是 >=0 的整数"
        assert isinstance(operand2, int) and operand2 >= 0, \
            f"前置条件失败：operand2必须是 >=0 的整数"
        assert operator in ('+', '-'), \
            f"前置条件失败：operator必须是'+'或'-'"

        self.operand1 = operand1
        self.operand2 = operand2
        self.operator = operator
        self._answer = self.calculate()

        # 后置条件检查
        if self.operator == '+':
            assert self._answer == self.operand1 + self.operand2
        else:
            assert self._answer == self.operand1 - self.operand2

    def calculate(self) -> int:
        if self.operator == '+':
            return self.operand1 + self.operand2
        elif self.operator == '-':
            return self.operand1 - self.operand2
        else:
            raise ValueError(f"不支持的运算符: {self.operator}")

    @property
    def answer(self) -> int:
        return self._answer

    def to_dict(self) -> dict:
        return {
            'operand1': self.operand1,
            'operand2': self.operand2,
            'operator': self.operator,
            'answer': self.answer,
            'display': f"{self.operand1} {self.operator} {self.operand2} = "
        }

    def __str__(self) -> str:
        return f"{self.operand1} {self.operator} {self.operand2} = {self.answer}"

    def __repr__(self) -> str:
        return f"Question({self.operand1}, {self.operand2}, '{self.operator}')"

    def __eq__(self, other) -> bool:
        if not isinstance(other, Question):
            return False
        if self.operator != other.operator:
            return False
        if self.operator == '+':
            return ((self.operand1 == other.operand1 and self.operand2 == other.operand2) or
                    (self.operand1 == other.operand2 and self.operand2 == other.operand1))
        else:
            return self.operand1 == other.operand1 and self.operand2 == other.operand2

    def __hash__(self) -> int:
        if self.operator == '+':
            a, b = min(self.operand1, self.operand2), max(self.operand1, self.operand2)
            return hash((a, b, '+'))
        else:
            return hash((self.operand1, self.operand2, '-'))
