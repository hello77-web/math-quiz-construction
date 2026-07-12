# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - CSV写入器

将练习数据、答案数据、评分结果写入CSV文件。

CSV格式规范：
    - UTF-8编码（BOM）
    - 含表头行
    - 使用逗号分隔
"""

import csv
import os
from datetime import datetime
from typing import List
from ..model.question import Question
from ..model.answer import Answer
from ..model.exercise_result import ExerciseResult


class CsvWriter:
    """
    CSV文件写入器

    支持以下写入模式：
        - 练习题写入（无答案）
        - 练习题带答案写入
        - 答案结果写入（判题结果）
    """

    @staticmethod
    def write_exercise(filepath: str, questions: List[Question],
                       include_answers: bool = False) -> str:
        """
        将练习题写入CSV文件。

        前置条件：
            - filepath 必须是一个有效的写入路径
            - questions 列表非空

        参数：
            filepath: 目标文件路径
            questions: 题目列表
            include_answers: 是否包含正确答案列

        返回：
            str: 实际写入的文件路径

        异常：
            IOError: 写入失败
            PermissionError: 权限不足
        """
        # 防御性编程：确保目标目录存在
        dir_path = os.path.dirname(filepath)
        if dir_path and not os.path.exists(dir_path):
            os.makedirs(dir_path, exist_ok=True)

        # 确保.csv扩展名
        if not filepath.lower().endswith('.csv'):
            filepath += '.csv'

        try:
            with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)

                # 写表头
                if include_answers:
                    writer.writerow(['题号', '操作数1', '运算符', '操作数2', '正确答案'])
                else:
                    writer.writerow(['题号', '操作数1', '运算符', '操作数2'])

                # 写数据行
                for i, q in enumerate(questions, start=1):
                    if include_answers:
                        writer.writerow([i, q.operand1, q.operator,
                                        q.operand2, q.answer])
                    else:
                        writer.writerow([i, q.operand1, q.operator,
                                        q.operand2])

            return filepath

        except PermissionError:
            raise PermissionError(f"无法写入文件，权限不足: {filepath}")
        except IOError as e:
            raise IOError(f"写入CSV文件失败: {e}")

    @staticmethod
    def write_answers(filepath: str, answers: List[Answer]) -> str:
        """
        将答案写入CSV文件。

        CSV格式：
            题号,操作数1,运算符,操作数2,正确答案,用户答案,是否正确

        参数：
            filepath: 目标文件路径
            answers: Answer对象列表

        返回：
            str: 实际写入的文件路径
        """
        # 确保目录存在
        dir_path = os.path.dirname(filepath)
        if dir_path and not os.path.exists(dir_path):
            os.makedirs(dir_path, exist_ok=True)

        if not filepath.lower().endswith('.csv'):
            filepath += '.csv'

        try:
            with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)

                # 写表头
                writer.writerow(['题号', '操作数1', '运算符', '操作数2',
                                '正确答案', '用户答案', '是否正确'])

                # 写数据行
                for i, a in enumerate(answers, start=1):
                    is_correct = '对' if a.is_correct else '错'
                    writer.writerow([
                        i,
                        a.question.operand1,
                        a.question.operator,
                        a.question.operand2,
                        a.correct_answer,
                        a.user_answer,
                        is_correct
                    ])

            return filepath

        except PermissionError:
            raise PermissionError(f"无法写入文件，权限不足: {filepath}")
        except IOError as e:
            raise IOError(f"写入CSV文件失败: {e}")

    @staticmethod
    def write_result(filepath: str, result: ExerciseResult) -> str:
        """
        将练习结果写入CSV文件。

        包含评分统计和详细答题记录。

        参数：
            filepath: 目标文件路径
            result: 练习结果对象

        返回：
            str: 实际写入的文件路径
        """
        dir_path = os.path.dirname(filepath)
        if dir_path and not os.path.exists(dir_path):
            os.makedirs(dir_path, exist_ok=True)

        if not filepath.lower().endswith('.csv'):
            filepath += '.csv'

        try:
            with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)

                # 写评分统计信息
                writer.writerow(['=== 练习评分统计 ==='])
                writer.writerow(['总题数', result.total])
                writer.writerow(['正确数', result.correct_count])
                writer.writerow(['错误数', result.wrong_count])
                writer.writerow(['得分', f"{result.score}分"])
                writer.writerow(['正确率', f"{result.accuracy}%"])
                writer.writerow(['等级', result.get_grade()])
                writer.writerow(['是否全对', '是' if result.is_perfect else '否'])
                writer.writerow(['评阅时间', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
                writer.writerow([])  # 空行

                # 写详细答题记录
                writer.writerow(['题号', '操作数1', '运算符', '操作数2',
                                '正确答案', '用户答案', '是否正确'])

                for i, a in enumerate(result.answers, start=1):
                    is_correct = '对' if a.is_correct else '错'
                    writer.writerow([
                        i,
                        a.question.operand1,
                        a.question.operator,
                        a.question.operand2,
                        a.correct_answer,
                        a.user_answer,
                        is_correct
                    ])

            return filepath

        except PermissionError:
            raise PermissionError(f"无法写入文件，权限不足: {filepath}")
        except IOError as e:
            raise IOError(f"写入结果CSV文件失败: {e}")
