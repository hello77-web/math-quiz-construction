# -*- coding: utf-8 -*-
"""
实验6：GUI软件构造 - 运算类型枚举

以多态替代条件：每个枚举值关联策略对象。
"""

from enum import Enum
from .addition_strategy import AdditionStrategy
from .subtraction_strategy import SubtractionStrategy


class OperationType(Enum):
    ADDITION = "add"
    SUBTRACTION = "sub"
    MIXED = "mix"

    @property
    def strategies(self):
        _add = AdditionStrategy()
        _sub = SubtractionStrategy()
        return {
            OperationType.ADDITION: [_add],
            OperationType.SUBTRACTION: [_sub],
            OperationType.MIXED: [_add, _sub],
        }[self]

    @property
    def strategy(self):
        """获取单个策略（用于计算）"""
        return self.strategies[0]

    @property
    def display_name(self) -> str:
        return {
            OperationType.ADDITION: "加法练习",
            OperationType.SUBTRACTION: "减法练习",
            OperationType.MIXED: "加减混合练习",
        }[self]

    @classmethod
    def from_string(cls, value: str) -> 'OperationType':
        value = value.strip().lower() if isinstance(value, str) else str(value)
        alias = {'add': cls.ADDITION, 'addition': cls.ADDITION,
                 'sub': cls.SUBTRACTION, 'subtraction': cls.SUBTRACTION,
                 'mix': cls.MIXED, 'mixed': cls.MIXED}
        if value not in alias:
            raise ValueError(f"无效的运算类型: '{value}'")
        return alias[value]

    @classmethod
    def from_operator(cls, operator: str) -> 'OperationType':
        if operator == '+':
            return cls.ADDITION
        elif operator == '-':
            return cls.SUBTRACTION
        raise ValueError(f"无效的运算符: '{operator}'")

    @classmethod
    def get_all_types(cls) -> list:
        return [{'value': t.value, 'name': t.display_name}
                for t in [cls.ADDITION, cls.SUBTRACTION, cls.MIXED]]
