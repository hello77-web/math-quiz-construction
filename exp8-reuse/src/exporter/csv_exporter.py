# -*- coding: utf-8 -*-
"""
实验8：基于复用的软件构造 - CSV导出器

将练习题导出为CSV格式，便于数据处理和导入导出。
"""

import csv
import os
from .exercise_exporter import ExerciseExporter
from ..model.exercise import Exercise


class CsvExporter(ExerciseExporter):
    """CSV格式导出器"""

    def export(self, exercise: Exercise, file_path: str) -> str:
        """将练习题导出为CSV文件

        Args:
            exercise: 练习题集合
            file_path: 输出文件路径
        Returns:
            实际保存的文件路径
        """
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        with open(file_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.writer(f)
            # 表头
            writer.writerow(['序号', '操作数1', '运算符', '操作数2', '正确答案', '题目'])
            # 数据行
            for i, question in enumerate(exercise, 1):
                writer.writerow([
                    i,
                    question.operand1,
                    question.operator,
                    question.operand2,
                    question.answer,
                    question.to_question_expression()
                ])

        return file_path

    def get_format(self) -> str:
        return 'csv'

    def get_file_extension(self) -> str:
        return '.csv'
