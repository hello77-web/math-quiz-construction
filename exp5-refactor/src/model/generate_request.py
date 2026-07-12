# -*- coding: utf-8 -*-
"""
实验5：软件重构与交付 - 生成请求参数对象（重构：提取参数对象）

重构前：exercise_service.generate_exercise(count=50, exercise_type='mix')
        多个散落参数传递，调用方需要记住每个参数的含义和顺序。

重构后：exercise_service.generate_exercise(GenerateRequest(count=50, op_type=OperationType.MIXED))
        参数封装为对象，语义清晰，易于扩展。
"""

from dataclasses import dataclass, field
from typing import Optional
from ..strategy.operation_type import OperationType


@dataclass
class GenerateRequest:
    """生成练习请求参数对象

    重构：引入参数对象（Introduce Parameter Object）
    将题目数量、运算类型、数值范围等散落参数封装为一个对象。

    属性：
        count: 题目数量 (1-200)
        op_type: 运算类型枚举 (ADDITION / SUBTRACTION / MIXED)
        min_value: 操作数最小值
        max_value: 操作数最大值
    """

    count: int = 20
    op_type: OperationType = OperationType.MIXED
    min_value: int = 0
    max_value: int = 100

    def __post_init__(self):
        """构造后验证——契约式编程"""
        assert isinstance(self.count, int) and 1 <= self.count <= 200, \
            f"前置条件失败：count必须在[1,200]，得到{self.count}"
        assert isinstance(self.op_type, OperationType), \
            f"前置条件失败：op_type必须是OperationType枚举"
        assert 0 <= self.min_value <= self.max_value <= 1000, \
            f"前置条件失败：数值范围[{self.min_value},{self.max_value}]无效"

    def to_dict(self) -> dict:
        return {
            'count': self.count,
            'op_type': self.op_type.name,
            'min_value': self.min_value,
            'max_value': self.max_value,
        }
