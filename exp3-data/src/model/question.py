# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - 题目类

本模块定义了Question类，用于封装一道口算题的数据和行为。
体现了面向对象的封装原则：
    - 将数据（操作数、运算符）和行为（计算答案）绑定在一起
    - 通过属性访问控制数据的可访问性

契约式编程：
    前置条件：operand1 >= 0, operand2 >= 0, operator in ['+', '-']
    后置条件：answer属性正确计算
"""


class Question:
    """
    口算题类

    封装一道口算题的数据和计算逻辑。

    属性：
        operand1 (int): 第一个操作数
        operand2 (int): 第二个操作数
        operator (str): 运算符 '+' 或 '-'
        _answer (int): 私有属性，存储计算结果

    设计原则：
        封装（Encapsulation）：
            - 数据和操作数据的方法绑定在类中
            - answer为私有属性，通过calculate()计算，通过属性访问

    契约：
        前置条件：operand1 >= 0, operand2 >= 0, operator in ('+', '-')
        后置条件：
            - operator == '+' => answer = operand1 + operand2
            - operator == '-' => answer = operand1 - operand2

    使用示例：
        >>> q = Question(3, 5, '+')
        >>> print(q)
        '3 + 5 = 8'
        >>> q.answer
        8
    """

    def __init__(self, operand1: int, operand2: int, operator: str):
        """
        初始化一道口算题。

        前置条件（契约检查）：
            - operand1 和 operand2 必须是非负整数
            - operator 必须是 '+' 或 '-'

        参数：
            operand1: 第一个操作数，范围 [0, 100]
            operand2: 第二个操作数，范围 [0, 100]
            operator: 运算符，'+' 或 '-'
        """
        # 契约式编程：前置条件检查
        assert isinstance(operand1, int) and operand1 >= 0, \
            f"前置条件失败：operand1必须是 >=0 的整数，实际值: {operand1}"
        assert isinstance(operand2, int) and operand2 >= 0, \
            f"前置条件失败：operand2必须是 >=0 的整数，实际值: {operand2}"
        assert operator in ('+', '-'), \
            f"前置条件失败：operator必须是'+'或'-'，实际值: {operator}"

        self.operand1 = operand1
        self.operand2 = operand2
        self.operator = operator
        # 私有属性：答案通过calculate()方法计算
        self._answer = self.calculate()

        # 后置条件检查：确保计算结果正确
        if self.operator == '+':
            assert self._answer == self.operand1 + self.operand2, \
                "后置条件失败：加法计算结果不正确"
        else:
            assert self._answer == self.operand1 - self.operand2, \
                "后置条件失败：减法计算结果不正确"

    def calculate(self) -> int:
        """
        计算结果。

        根据运算符计算操作数的结果。

        返回：
            int: 计算结果
        """
        if self.operator == '+':
            return self.operand1 + self.operand2
        elif self.operator == '-':
            return self.operand1 - self.operand2
        else:
            raise ValueError(f"不支持的运算符: {self.operator}")

    @property
    def answer(self) -> int:
        """只读属性：获取计算结果"""
        return self._answer

    def to_dict(self) -> dict:
        """将题目转换为字典格式（用于JSON序列化）"""
        return {
            'operand1': self.operand1,
            'operand2': self.operand2,
            'operator': self.operator,
            'answer': self.answer
        }

    def to_display_dict(self, show_answer: bool = False) -> dict:
        """将题目转换为用于显示的字典格式"""
        d = {
            'operand1': self.operand1,
            'operand2': self.operand2,
            'operator': self.operator,
            'display': f"{self.operand1} {self.operator} {self.operand2} = "
        }
        if show_answer:
            d['answer'] = self.answer
        return d

    def __str__(self) -> str:
        return f"{self.operand1} {self.operator} {self.operand2} = {self.answer}"

    def __repr__(self) -> str:
        return f"Question({self.operand1}, {self.operand2}, '{self.operator}')"

    def __eq__(self, other) -> bool:
        """判断两道题是否相等"""
        if not isinstance(other, Question):
            return False
        if self.operator != other.operator:
            return False
        if self.operator == '+':
            return (
                (self.operand1 == other.operand1 and self.operand2 == other.operand2) or
                (self.operand1 == other.operand2 and self.operand2 == other.operand1)
            )
        else:
            return self.operand1 == other.operand1 and self.operand2 == other.operand2

    def __hash__(self) -> int:
        """哈希值计算，用于去重"""
        if self.operator == '+':
            a, b = min(self.operand1, self.operand2), max(self.operand1, self.operand2)
            return hash((a, b, '+'))
        else:
            return hash((self.operand1, self.operand2, '-'))
