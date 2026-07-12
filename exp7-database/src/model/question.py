# -*- coding: utf-8 -*-
"""
实验7：应用数据库 - 题目类

基于OOP架构的口算题目模型，支持从数据库行构建。
"""


class Question:
    """口算题类

    属性：
        operand1: 操作数1
        operand2: 操作数2
        operator: 运算符（'+' 或 '-'）
        answer: 正确答案
        id: 数据库ID（从数据库加载时有值）
        difficulty: 难度等级
    """

    def __init__(self, operand1: int, operand2: int, operator: str,
                 answer: int = None, question_id: int = None, difficulty: str = 'medium'):
        assert isinstance(operand1, int) and operand1 >= 0, "operand1必须是非负整数"
        assert isinstance(operand2, int) and operand2 >= 0, "operand2必须是非负整数"
        assert operator in ('+', '-'), f"operator必须是'+'或'-'，得到'{operator}'"

        self._operand1 = operand1
        self._operand2 = operand2
        self._operator = operator
        self._answer = answer if answer is not None else self._calculate()
        self._id = question_id
        self._difficulty = difficulty

    def _calculate(self) -> int:
        """计算正确答案"""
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

    @property
    def difficulty(self) -> str:
        return self._difficulty

    def to_dict(self) -> dict:
        return {
            'id': self._id,
            'operand1': self._operand1,
            'operand2': self._operand2,
            'operator': self._operator,
            'answer': self._answer,
            'difficulty': self._difficulty,
            'display': f"{self._operand1} {self._operator} {self._operand2} = "
        }

    @classmethod
    def from_db_row(cls, row: dict) -> 'Question':
        """从数据库行构建Question对象"""
        return cls(
            operand1=row['operand1'],
            operand2=row['operand2'],
            operator=row['operator'],
            answer=row['answer'],
            question_id=row['id'],
            difficulty=row.get('difficulty', 'medium')
        )

    def __str__(self) -> str:
        return f"{self._operand1} {self._operator} {self._operand2} = {self._answer}"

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
