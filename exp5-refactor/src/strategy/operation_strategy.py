# -*- coding: utf-8 -*-
"""
实验5：软件重构与交付 - 运算策略抽象基类（策略模式）

重构说明：
    - 新增calculate(operand1, operand2)方法，支持直接计算
    - generate方法支持数值范围参数
"""

from abc import ABC, abstractmethod


class OperationStrategy(ABC):
    """运算策略接口（抽象基类）"""

    @abstractmethod
    def generate(self, min_value: int = 0, max_value: int = 100):
        """生成一道题目"""
        pass

    @abstractmethod
    def calculate(self, operand1: int, operand2: int) -> int:
        """计算两个操作数的结果"""
        pass

    @abstractmethod
    def get_operator(self) -> str:
        """获取运算符"""
        pass

    @abstractmethod
    def get_name(self) -> str:
        """获取策略名称"""
        pass
