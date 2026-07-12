# -*- coding: utf-8 -*-
"""
实验8：基于复用的软件构造 - 导出器抽象基类

定义统一的导出接口，各具体导出器实现不同的格式输出。
这是模板方法模式的基础——所有导出器共享相同的接口契约。
"""

from abc import ABC, abstractmethod
from ..model.exercise import Exercise


class ExerciseExporter(ABC):
    """导出器抽象基类

    所有格式导出器（Word、CSV、HTML等）都实现此接口。
    通过工厂方法模式创建具体实例。

    抽象方法：
        export(exercise, file_path) - 将练习题导出到指定文件
        get_format() - 返回导出格式名称
    """

    @abstractmethod
    def export(self, exercise: Exercise, file_path: str) -> str:
        """将练习题导出到文件

        Args:
            exercise: 练习题集合
            file_path: 输出文件路径
        Returns:
            实际保存的文件路径
        """
        pass

    @abstractmethod
    def get_format(self) -> str:
        """获取导出格式名称

        Returns:
            格式名称（如 'word', 'csv', 'html'）
        """
        pass

    @abstractmethod
    def get_file_extension(self) -> str:
        """获取文件扩展名

        Returns:
            文件扩展名（如 '.docx', '.csv', '.html'）
        """
        pass
