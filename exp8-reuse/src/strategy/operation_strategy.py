# -*- coding: utf-8 -*-
"""实验8：基于复用的软件构造 - 运算策略抽象基类（策略模式）"""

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
