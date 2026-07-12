# -*- coding: utf-8 -*-
"""
实验5：软件重构与交付 - 练习题服务接口（重构：提取接口）

重构前：ExerciseService是具体类，调用方直接依赖具体实现。
重构后：提取IExerciseService抽象基类，调用方依赖抽象接口（依赖倒置原则）。
"""

from abc import ABC, abstractmethod
from ..model.exercise import Exercise
from ..model.generate_request import GenerateRequest


class IExerciseService(ABC):
    """练习题服务接口（抽象基类）

    重构：提取接口（Extract Interface）
    定义服务契约，具体实现由ExerciseService提供。
    """

    @abstractmethod
    def generate_exercise(self, request: GenerateRequest) -> Exercise:
        """根据生成请求生成练习题集合

        参数：
            request: 生成请求参数对象

        返回：
            Exercise: 练习题集合
        """
        pass

    @abstractmethod
    def get_available_types(self) -> list:
        """获取所有可用的练习类型"""
        pass

    @abstractmethod
    def get_type_name(self, op_type_value: str) -> str:
        """获取类型的显示名称"""
        pass
