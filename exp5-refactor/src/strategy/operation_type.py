# -*- coding: utf-8 -*-
"""
实验5：软件重构与交付 - 运算类型枚举（重构：以多态替代条件）

重构前：ExerciseService中用if-elif-else判断exercise_type字符串：
    if exercise_type == 'add': ...
    elif exercise_type == 'sub': ...
    else: ...  (混合)

重构后：用Enum枚举定义运算类型，每个枚举值关联对应的策略列表。
    遍历op_type.strategies即可获取策略，无需条件判断。
"""

from enum import Enum
from .addition_strategy import AdditionStrategy
from .subtraction_strategy import SubtractionStrategy


class OperationType(Enum):
    """运算类型枚举

    重构：以多态替代条件（Replace Conditional with Polymorphism）
    每个枚举值关联对应的策略对象列表，调用方无需if-else判断。
    """

    ADDITION = "add"
    SUBTRACTION = "sub"
    MIXED = "mix"

    @property
    def strategies(self):
        """获取该类型对应的所有策略对象列表"""
        _addition = AdditionStrategy()
        _subtraction = SubtractionStrategy()
        strategy_map = {
            OperationType.ADDITION: [_addition],
            OperationType.SUBTRACTION: [_subtraction],
            OperationType.MIXED: [_addition, _subtraction],
        }
        return strategy_map[self]

    @property
    def display_name(self) -> str:
        """获取类型的中文显示名称"""
        name_map = {
            OperationType.ADDITION: "加法练习",
            OperationType.SUBTRACTION: "减法练习",
            OperationType.MIXED: "加减混合练习",
        }
        return name_map[self]

    @property
    def operators(self) -> list:
        """获取该类型包含的运算符列表"""
        return [s.get_operator() for s in self.strategies]

    @classmethod
    def from_string(cls, value: str) -> 'OperationType':
        """从字符串创建枚举（容错处理）"""
        value = value.strip().lower() if isinstance(value, str) else str(value)
        alias_map = {
            'add': cls.ADDITION,
            'addition': cls.ADDITION,
            'sub': cls.SUBTRACTION,
            'subtraction': cls.SUBTRACTION,
            'mix': cls.MIXED,
            'mixed': cls.MIXED,
        }
        if value not in alias_map:
            raise ValueError(f"无效的运算类型: '{value}'，有效值: add, sub, mix")
        return alias_map[value]

    @classmethod
    def from_operator(cls, operator: str) -> 'OperationType':
        """从运算符创建枚举"""
        if operator == '+':
            return cls.ADDITION
        elif operator == '-':
            return cls.SUBTRACTION
        else:
            raise ValueError(f"无效的运算符: '{operator}'")

    @classmethod
    def get_all_types(cls) -> list:
        """获取所有可用类型（用于下拉列表渲染）"""
        return [
            {'value': t.value, 'name': t.display_name}
            for t in [cls.ADDITION, cls.SUBTRACTION, cls.MIXED]
        ]
