# -*- coding: utf-8 -*-
"""
实验2：面向对象的软件构造 - 打印视图类

本模块定义了ExercisePrinter类，负责将Exercise对象格式化为不同输出格式。

设计原则：
    单一职责原则（SRP）：
        - 只负责格式化输出，不涉及题目生成逻辑
    开放封闭原则（OCP）：
        - 可通过继承扩展新的输出格式（如PDF、CSV等）
"""

from typing import List, Dict
from ..model.exercise import Exercise


class ExercisePrinter:
    """
    练习题格式化打印器

    将Exercise对象格式化为：
        - JSON格式（供Web API使用）
        - 文本格式（供控制台显示）

    使用示例：
        >>> printer = ExercisePrinter()
        >>> json_data = printer.format_as_json(exercise, show_answer=False)
        >>> text = printer.format_as_text(exercise, show_answer=True)
    """

    def format_as_json(self, exercise: Exercise, show_answer: bool = False) -> List[Dict]:
        """
        将练习题集合格式化为JSON数据结构。

        每行包含5道题，便于前端渲染为表格。

        参数：
            exercise: 练习题集合
            show_answer: 是否包含答案

        返回：
            list[list[dict]]: 二维数组，每行最多5道题
        """
        rows = []
        items_per_row = 5
        questions = exercise.get_all()

        for i in range(0, len(questions), items_per_row):
            row = []
            for j in range(i, min(i + items_per_row, len(questions))):
                row.append(questions[j].to_display_dict(show_answer))
            rows.append(row)

        return rows

    def format_as_text(self, exercise: Exercise, show_answer: bool = False) -> str:
        """
        将练习题集合格式化为纯文本。

        每行显示5道题，对齐排列。

        参数：
            exercise: 练习题集合
            show_answer: 是否显示答案

        返回：
            str: 格式化后的文本
        """
        lines = []
        items_per_row = 5
        questions = exercise.get_all()

        for i in range(0, len(questions), items_per_row):
            line_parts = []
            for j in range(i, min(i + items_per_row, len(questions))):
                q = questions[j]
                if show_answer:
                    line_parts.append(
                        f"{q.operand1:>3} {q.operator} {q.operand2:<3} = {q.answer:<4}"
                    )
                else:
                    line_parts.append(
                        f"{q.operand1:>3} {q.operator} {q.operand2:<3} = ___"
                    )
            lines.append("    ".join(line_parts))

        return "\n".join(lines)
