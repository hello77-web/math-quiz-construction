# -*- coding: utf-8 -*-
"""CSV读取器（防御性编程 + 正则解析）"""
import csv
import re
import os
from typing import List, Optional
from ..model.question import Question
from ..model.answer import Answer


class CsvReader:
    """CSV文件读取器，防御性处理各种异常"""

    LINE_PATTERN_EXERCISE = re.compile(
        r'^\s*(\d+)\s*,\s*(\d+)\s*,\s*([+\-*/])\s*,\s*(\d+)\s*,\s*(-?\d+)\s*$'
    )

    @staticmethod
    def read_questions(filepath: str) -> List[Question]:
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
                    if not row or all(cell.strip() == '' for cell in row):
                        continue
                    first_cell = row[0].strip()
                    if first_cell.startswith('#') or first_cell.lower() in ('题号', 'id', 'index', 'no', '序号'):
                        continue
                    try:
                        if len(row) < 5:
                            errors.append(f"行{line_num}: 列数不足")
                            continue
                        cells = [c.strip() for c in row]
                        operand1 = int(cells[1])
                        operator = cells[2].strip()
                        operand2 = int(cells[3])
                        if not re.match(r'^[+\-]$', operator):
                            raise ValueError(f"无效运算符: '{operator}'")
                        questions.append(Question(operand1, operand2, operator))
                    except (ValueError, IndexError) as e:
                        errors.append(f"行{line_num}: {e}")
        except PermissionError:
            raise PermissionError(f"无法读取文件，权限不足: {filepath}")

        if errors:
            print(f"CSV读取警告: 共{len(errors)}行解析失败")

        return questions

    @staticmethod
    def read_answers(filepath: str) -> List[Answer]:
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"CSV文件不存在: {filepath}")

        answers = []
        try:
            with open(filepath, 'r', encoding='utf-8-sig') as f:
                reader = csv.reader(f)
                for line_num, row in enumerate(reader, start=1):
                    if not row or all(cell.strip() == '' for cell in row):
                        continue
                    first_cell = row[0].strip()
                    if first_cell.startswith('#') or first_cell.lower() in ('题号', 'id', '序号'):
                        continue
                    try:
                        if len(row) < 7:
                            continue
                        cells = [c.strip() for c in row]
                        q = Question(int(cells[1]), int(cells[3]), cells[2])
                        answers.append(Answer(q, int(cells[5])))
                    except (ValueError, IndexError):
                        continue
        except PermissionError:
            raise PermissionError(f"无法读取文件")

        return answers
