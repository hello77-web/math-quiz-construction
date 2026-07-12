# -*- coding: utf-8 -*-
"""
实验8：基于复用的软件构造 - 工厂方法模式

设计模式：工厂方法模式（Factory Method Pattern）

设计意图：
    定义一个创建对象的接口，让子类决定实例化哪一个类。
    工厂方法使一个类的实例化延迟到其子类。

在本项目中的应用：
    ExporterFactory 是工厂类，根据传入的格式参数（'word', 'csv', 'html'），
    创建并返回对应的导出器实例。调用方无需知道具体导出器的类名和构造细节。

优点：
    1. 调用方与具体导出器解耦，只需指定格式名称
    2. 新增格式时只需添加导出器类并在工厂注册，符合开闭原则
    3. 统一管理导出器的创建逻辑

UML类图：
    ┌──────────────────────┐
    │  ExerciseExporter    │  ◄── 抽象产品（ABC）
    │  (ABC)               │
    └──────────┬───────────┘
               │
    ┌──────────┼───────────────────┐
    │          │                   │
    ▼          ▼                   ▼
┌────────┐ ┌────────┐       ┌──────────┐
│ Word   │ │ CSV    │       │ HTML     │  ◄── 具体产品
│Exporter│ │Exporter│       │ Exporter │
└────────┘ └────────┘       └──────────┘
               ▲
               │ creates
    ┌──────────┴───────────┐
    │  ExporterFactory     │  ◄── 工厂
    │  +create_exporter()  │
    └──────────────────────┘
"""

from ..exporter.exercise_exporter import ExerciseExporter
from ..exporter.word_exporter import WordExporter
from ..exporter.csv_exporter import CsvExporter
from ..exporter.html_exporter import HtmlExporter


class ExporterFactory:
    """导出器工厂（工厂方法模式）

    根据格式名称创建对应的导出器实例。

    使用方式：
        exporter = ExporterFactory.create_exporter('word')
        exporter.export(exercise, 'output.docx')
    """

    # 格式与导出器类的映射表
    _EXPORTER_MAP = {
        'word': WordExporter,
        'csv': CsvExporter,
        'html': HtmlExporter,
    }

    @classmethod
    def create_exporter(cls, format_name: str) -> ExerciseExporter:
        """工厂方法：创建指定格式的导出器

        Args:
            format_name: 格式名称（'word', 'csv', 'html'）
        Returns:
            导出器实例
        Raises:
            ValueError: 不支持的格式
        """
        format_name = format_name.lower().strip()
        exporter_class = cls._EXPORTER_MAP.get(format_name)
        if exporter_class is None:
            supported = ', '.join(cls._EXPORTER_MAP.keys())
            raise ValueError(f"不支持的导出格式: '{format_name}'，支持的格式: {supported}")
        return exporter_class()

    @classmethod
    def get_supported_formats(cls) -> list:
        """获取所有支持的导出格式

        Returns:
            [{'value': 'word', 'name': 'Word文档', 'extension': '.docx'}, ...]
        """
        format_info = {
            'word': {'name': 'Word文档', 'extension': '.docx'},
            'csv': {'name': 'CSV文件', 'extension': '.csv'},
            'html': {'name': 'HTML网页', 'extension': '.html'},
        }
        return [
            {'value': k, 'name': v['name'], 'extension': v['extension']}
            for k, v in format_info.items()
        ]

    @classmethod
    def register_exporter(cls, format_name: str, exporter_class: type):
        """注册新的导出器（扩展点）

        允许在不修改工厂代码的情况下添加新格式，符合开闭原则。

        Args:
            format_name: 格式名称
            exporter_class: 导出器类（必须继承ExerciseExporter）
        """
        if not issubclass(exporter_class, ExerciseExporter):
            raise TypeError("导出器必须继承ExerciseExporter")
        cls._EXPORTER_MAP[format_name.lower()] = exporter_class
