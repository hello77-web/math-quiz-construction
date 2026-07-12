# -*- coding: utf-8 -*-
"""
实验8：基于复用的软件构造 - 题目类

复用实验7的OOP架构，支持导出和适配功能。
"""


class Question:
    """口算题类"""

    def __init__(self, operand1: int, operand2: int, operator: str,
                 answer: int = None, question_id: int = None):
        assert isinstance(operand1, int) and operand1 >= 0, "operand1必须是非负整数"
        assert isinstance(operand2, int) and operand2 >= 0, "operand2必须是非负整数"
        assert operator in ('+', '-'), f"operator必须是'+'或'-'，得到'{operator}'"

        self._operand1 = operand1
        self._operand2 = operand2
        self._operator = operator
        self._answer = answer if answer is not None else self._calculate()
        self._id = question_id

    def _calculate(self) -> int:
        if self._operator == '+':
            return self._operand1 + self._operand2
        else:
            return self._operand1 - self._operand2

    @property
    def id(self):
        return self._id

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
            'id': self._id,
            'operand1': self._operand1,
            'operand2': self._operand2,
            'operator': self._operator,
            'answer': self._answer,
            'display': f"{self._operand1} {self._operator} {self._operand2} = "
        }

    def to_expression(self) -> str:
        """转为算式字符串"""
        return f"{self._operand1} {self._operator} {self._operand2} = {self._answer}"

    def to_question_expression(self) -> str:
        """转为题目字符串（不含答案）"""
        return f"{self._operand1} {self._operator} {self._operand2} = "

    def __str__(self) -> str:
        return self.to_expression()

    def __repr__(self) -> str:
        return f"Question({self._operand1}, {self._operand2}, '{self._operator}')"

    def __eq__(self, other) -> bool:
        if not isinstance(other, Question):
            return False
        return (self._operand1 == other._operand1 and
                self._operand2 == other._operand2 and
                self._operator == other._operator)

    def __hash__(self) -> int:
        return hash((self._operand1, self._operand2, self._operator))
