# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - CSV读取器

使用csv模块和re模块解析CSV文件，采用防御性编程处理各种异常情况。

防御性编程：
    - 文件不存在异常处理
    - 格式错误异常处理
    - 空行跳过
    - 数据类型验证
"""

import csv
import re
import os
from typing import List, Dict, Optional
from ..model.question import Question
from ..model.answer import Answer


class CsvReader:
    """
    CSV文件读取器

    读取存储了练习数据的CSV文件，解析为Question或Answer对象列表。

    支持的CSV格式：
        练习题格式：题号,操作数1,运算符,操作数2,正确答案
        答案格式：题号,操作数1,运算符,操作数2,正确答案,用户答案,是否正确

    防御性编程特性：
        - 检查文件是否存在
        - 跳过空行和注释行（#开头）
        - 验证每行列数
        - 验证运算符和数值有效性
        - 详细错误报告
    """

    # CSV行格式正则：匹配数字,数字,运算符,数字,数字 或带更多列
    # 练习题行：题号,操作数1,运算符,操作数2,正确答案
    LINE_PATTERN_EXERCISE = re.compile(
        r'^\s*(\d+)\s*,\s*(\d+)\s*,\s*([+\-*/])\s*,\s*(\d+)\s*,\s*(-?\d+)\s*$'
    )

    # 答案行：题号,操作数1,运算符,操作数2,正确答案,用户答案,是否正确
    LINE_PATTERN_ANSWER = re.compile(
        r'^\s*(\d+)\s*,\s*(\d+)\s*,\s*([+\-*/])\s*,\s*(\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(True|False|Yes|No|对|错|[01])\s*$'
    )

    @staticmethod
    def read_questions(filepath: str) -> List[Question]:
        """
        从CSV文件读取练习题列表。

        前置条件：
            - filepath 必须是存在的CSV文件路径

        参数：
            filepath: CSV文件路径

        返回：
            List[Question]: Question对象列表

        异常处理：
            FileNotFoundError: 文件不存在
            ValueError: 格式错误或数据无效
        """
        # 防御性编程：检查文件是否存在
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"CSV文件不存在: {filepath}")

        if not filepath.lower().endswith('.csv'):
            raise ValueError(f"文件格式不正确，需要.csv文件: {filepath}")

        questions = []
        errors = []

        try:
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)

                for line_num, row in enumerate(reader, start=1):
                    # 防御性编程：跳过空行
                    if not row or len(row) == 0:
                        continue

                    # 跳过全空行
                    if all(cell.strip() == '' for cell in row):
                        continue

                    # 跳过注释行（#开头）
                    if row[0].strip().startswith('#'):
                        continue

                    # 跳过表头行
                    first_cell = row[0].strip().lower()
                    if first_cell in ('题号', 'id', 'index', 'no', '序号', 'number'):
                        continue

                    try:
                        # 防御性编程：验证列数（至少5列）
                        if len(row) < 5:
                            errors.append(f"行{line_num}: 列数不足(需要至少5列，实际{len(row)}列)")
                            continue

                        question = CsvReader._parse_question_row(row, line_num)
                        if question:
                            questions.append(question)
                    except (ValueError, IndexError) as e:
                        errors.append(f"行{line_num}: 解析失败 - {e}")

        except PermissionError:
            raise PermissionError(f"无法读取文件，权限不足: {filepath}")
        except UnicodeDecodeError:
            raise ValueError(f"文件编码错误，请使用UTF-8编码: {filepath}")

        # 防御性编程：报告错误但不中断
        if errors:
            print(f"CSV读取警告: 共{len(errors)}行解析失败")
            for err in errors[:5]:  # 最多显示前5个错误
                print(f"  - {err}")
            if len(errors) > 5:
                print(f"  ... 还有{len(errors) - 5}个错误")

        return questions

    @staticmethod
    def read_answers(filepath: str) -> List[Answer]:
        """
        从CSV文件读取答案列表。

        参数：
            filepath: CSV文件路径

        返回：
            List[Answer]: Answer对象列表
        """
        # 防御性编程：检查文件是否存在
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"CSV文件不存在: {filepath}")

        answers = []
        errors = []

        try:
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)

                for line_num, row in enumerate(reader, start=1):
                    # 跳过空行
                    if not row or all(cell.strip() == '' for cell in row):
                        continue

                    # 跳过注释行和表头行
                    first_cell = row[0].strip().lower()
                    if first_cell.startswith('#') or first_cell in ('题号', 'id', 'index', 'no', '序号'):
                        continue

                    try:
                        if len(row) < 7:
                            errors.append(f"行{line_num}: 列数不足(需要至少7列)")
                            continue

                        answer = CsvReader._parse_answer_row(row, line_num)
                        if answer:
                            answers.append(answer)
                    except (ValueError, IndexError) as e:
                        errors.append(f"行{line_num}: 解析失败 - {e}")

        except PermissionError:
            raise PermissionError(f"无法读取文件，权限不足: {filepath}")

        if errors:
            print(f"CSV答案读取警告: 共{len(errors)}行解析失败")
            for err in errors[:5]:
                print(f"  - {err}")

        return answers

    @staticmethod
    def _parse_question_row(row: List[str], line_num: int) -> Optional[Question]:
        """
        解析一行练习题数据。

        使用正则验证和解析CSV行。

        参数：
            row: CSV行数据列表
            line_num: 行号（用于错误报告）

        返回：
            Question对象，解析失败返回None
        """
        # 使用csv模块解析行，再用正则验证
        try:
            # 去除每个单元格的前后空格
            cells = [cell.strip() for cell in row]

            # 提取字段
            index = int(cells[0])
            operand1 = int(cells[1])
            operator = cells[2].strip()
            operand2 = int(cells[3])
            correct_answer = int(cells[4])

            # 防御性编程：验证运算符（使用正则）
            if not re.match(r'^[+\-*/]$', operator):
                raise ValueError(f"无效的运算符: '{operator}'，只支持 + - * /")

            # 限制只支持加法减法
            if operator not in ('+', '-'):
                raise ValueError(f"不支持的运算符: '{operator}'，当前只支持 + 和 -")

            # 验证数据范围
            if not (0 <= operand1 <= 100):
                raise ValueError(f"操作数1超出范围[0,100]: {operand1}")
            if not (0 <= operand2 <= 100):
                raise ValueError(f"操作数2超出范围[0,100]: {operand2}")

            # 验证计算正确性（交叉验证CSV中的正确答案）
            expected = operand1 + operand2 if operator == '+' else operand1 - operand2
            if correct_answer != expected:
                raise ValueError(
                    f"正确答案不匹配: CSV中为{correct_answer}，"
                    f"计算结果为{expected} ({operand1}{operator}{operand2})"
                )

            return Question(operand1, operand2, operator)

        except (ValueError, TypeError) as e:
            raise ValueError(f"行{line_num}数据解析错误: {e}")

    @staticmethod
    def _parse_answer_row(row: List[str], line_num: int) -> Optional[Answer]:
        """
        解析一行答案数据。

        参数：
            row: CSV行数据列表
            line_num: 行号

        返回：
            Answer对象，解析失败返回None
        """
        try:
            cells = [cell.strip() for cell in row]

            operand1 = int(cells[1])
            operator = cells[2].strip()
            operand2 = int(cells[3])
            correct_answer = int(cells[4])
            user_answer = int(cells[5])
            is_correct_str = cells[6].strip()

            # 验证运算符
            if not re.match(r'^[+\-]$', operator):
                raise ValueError(f"无效运算符: {operator}")

            # 创建Question对象
            question = Question(operand1, operand2, operator)

            # 验证CSV中正确答案与计算一致
            if correct_answer != question.answer:
                raise ValueError(
                    f"CSV正确答案({correct_answer})与计算值({question.answer})不一致"
                )

            # 创建Answer对象
            answer = Answer(question, user_answer)

            # 验证is_correct标记与计算结果一致
            is_correct_bool = is_correct_str.lower() in ('true', 'yes', '对', '1')
            if is_correct_bool != answer.is_correct:
                raise ValueError(
                    f"CSV中is_correct标记({is_correct_str})与计算结果({answer.is_correct})不一致"
                )

            return answer

        except (ValueError, TypeError) as e:
            raise ValueError(f"行{line_num}答案解析错误: {e}")
