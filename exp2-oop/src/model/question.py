# -*- coding: utf-8 -*-
"""
实验2：面向对象的软件构造 - 题目类

本模块定义了Question类，用于封装一道口算题的数据和行为。
体现了面向对象的封装原则：
    - 将数据（操作数、运算符）和行为（计算答案）绑定在一起
    - 通过属性访问控制数据的可访问性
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

        参数：
            operand1: 第一个操作数，范围 [0, 100]
            operand2: 第二个操作数，范围 [0, 100]
            operator: 运算符，'+' 或 '-'
        """
        self.operand1 = operand1
        self.operand2 = operand2
        self.operator = operator
        # 私有属性：答案通过calculate()方法计算
        self._answer = self.calculate()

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
        """
        将题目转换为字典格式（用于JSON序列化）。

        返回：
            dict: 包含题目所有信息的字典
        """
        return {
            'operand1': self.operand1,
            'operand2': self.operand2,
            'operator': self.operator,
            'answer': self.answer
        }

    def to_display_dict(self, show_answer: bool = False) -> dict:
        """
        将题目转换为用于显示的字典格式。

        参数：
            show_answer: 是否包含答案

        返回：
            dict: 显示用的题目数据
        """
        d = {
            'operand1': self.operand1,
            'operand2': self.operand2,
            'operator': self.operator,
        }
        if show_answer:
            d['answer'] = self.answer
        return d

    def __str__(self) -> str:
        """
        字符串表示。

        返回格式："3 + 5 = 8"

        体现了多态：重写基类Object的__str__方法
        """
        return f"{self.operand1} {self.operator} {self.operand2} = {self.answer}"

    def __repr__(self) -> str:
        """调试用字符串表示"""
        return f"Question({self.operand1}, {self.operand2}, '{self.operator}')"

    def __eq__(self, other) -> bool:
        """
        判断两道题是否相等。

        加法满足交换律，所以操作数顺序无关。
        减法则必须顺序一致。

        参数：
            other: 另一个Question对象

        返回：
            bool: 是否相等
        """
        if not isinstance(other, Question):
            return False

        if self.operator != other.operator:
            return False

        if self.operator == '+':
            # 加法：操作数顺序无关
            return (
                (self.operand1 == other.operand1 and self.operand2 == other.operand2) or
                (self.operand1 == other.operand2 and self.operand2 == other.operand1)
            )
        else:
            # 减法：操作数顺序必须一致
            return self.operand1 == other.operand1 and self.operand2 == other.operand2

    def __hash__(self) -> int:
        """
        哈希值计算。

        加法题：对操作数排序后计算哈希，确保交换律下的相等
        减法题：按原始顺序计算哈希

        使Question可以放入set中进行去重。
        """
        if self.operator == '+':
            a, b = min(self.operand1, self.operand2), max(self.operand1, self.operand2)
            return hash((a, b, '+'))
        else:
            return hash((self.operand1, self.operand2, '-'))
