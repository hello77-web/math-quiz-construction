# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - 数据验证器

使用正则表达式和防御性编程验证数据格式、范围、类型。

验证功能：
    - 操作数范围检查
    - 运算符有效性检查
    - 答案格式验证
    - 文件名安全检查
    - CSV内容完整性检查
"""

import re
import os
from typing import Any, List, Optional, Tuple


class DataValidator:
    """
    数据验证器

    提供静态方法用于验证各类数据输入的合法性。

    防御性编程原则：
        - 对外部输入进行全面验证
        - 使用正则表达式进行模式匹配
        - 提供清晰的错误消息
    """

    # 操作数范围
    OPERAND_MIN = 0
    OPERAND_MAX = 100

    # 运算符模式
    OPERATOR_PATTERN = re.compile(r'^[+\-]$')

    # 题目数量范围
    QUESTION_COUNT_MIN = 1
    QUESTION_COUNT_MAX = 200

    # 文件名安全模式：只允许字母、数字、下划线、中划线、点
    FILENAME_SAFE_PATTERN = re.compile(r'^[\w\-\.]+$')

    # 整数模式
    INTEGER_PATTERN = re.compile(r'^[\-]?\d+$')

    # CSV行模式
    CSV_ROW_PATTERN = re.compile(r'^\d+\s*,\s*\d+\s*,\s*[+\-*/]\s*,\s*\d+')

    @classmethod
    def validate_operand(cls, value: Any, name: str = "操作数") -> int:
        """
        验证操作数值。

        前置条件：value必须是整数类型
        后置条件：返回值在 [0, 100] 范围内

        参数：
            value: 要验证的值
            name: 字段名（用于错误消息）

        返回：
            int: 验证后的整数值

        异常：
            ValueError: 值无效
        """
        if isinstance(value, str):
            if not cls.INTEGER_PATTERN.match(value.strip()):
                raise ValueError(f"{name}格式无效: '{value}'，必须是整数")
            value = int(value.strip())

        if not isinstance(value, int):
            raise ValueError(f"{name}类型错误: 需要整数，实际为{type(value).__name__}")

        if not (cls.OPERAND_MIN <= value <= cls.OPERAND_MAX):
            raise ValueError(
                f"{name}超出范围: {value}，"
                f"有效范围[{cls.OPERAND_MIN}, {cls.OPERAND_MAX}]"
            )

        return value

    @classmethod
    def validate_operator(cls, value: str) -> str:
        """
        验证运算法。

        前置条件：value必须是 '+' 或 '-'

        参数：
            value: 运算符字符串

        返回：
            str: 验证后的运算符

        异常：
            ValueError: 运算符无效
        """
        value = value.strip() if isinstance(value, str) else str(value)

        if not cls.OPERATOR_PATTERN.match(value):
            raise ValueError(f"无效的运算符: '{value}'，只支持 '+' 和 '-'")

        return value

    @classmethod
    def validate_question_count(cls, value: Any) -> int:
        """
        验证题目数量。

        参数：
            value: 题目数量值

        返回：
            int: 验证后的题目数量

        异常：
            ValueError: 数量无效
        """
        if isinstance(value, str):
            if not cls.INTEGER_PATTERN.match(value.strip()):
                raise ValueError(f"题目数量格式无效: '{value}'")
            value = int(value.strip())

        if not isinstance(value, int):
            raise ValueError(f"题目数量类型错误: {type(value).__name__}")

        if not (cls.QUESTION_COUNT_MIN <= value <= cls.QUESTION_COUNT_MAX):
            raise ValueError(
                f"题目数量超出范围: {value}，"
                f"有效范围[{cls.QUESTION_COUNT_MIN}, {cls.QUESTION_COUNT_MAX}]"
            )

        return value

    @classmethod
    def validate_answer_format(cls, value: Any) -> int:
        """
        验证答案格式。

        答案必须是整数（可以是负数）。

        参数：
            value: 答案值

        返回：
            int: 验证后的答案

        异常：
            ValueError: 格式无效
        """
        if isinstance(value, str):
            value = value.strip()
            if not cls.INTEGER_PATTERN.match(value):
                raise ValueError(f"答案格式无效（需要整数）: '{value}'")
            return int(value)

        if isinstance(value, (int, float)):
            return int(value)

        raise ValueError(f"答案类型无效: {type(value).__name__}")

    @classmethod
    def validate_exercise_type(cls, value: str) -> str:
        """
        验证练习类型参数。

        参数：
            value: 'add', 'sub', 'mix' 之一

        返回：
            str: 验证后的类型

        异常：
            ValueError: 类型无效
        """
        value = value.strip().lower() if isinstance(value, str) else str(value)
        valid_types = ('add', 'sub', 'mix', 'addition', 'subtraction', 'mixed')

        if value not in valid_types:
            raise ValueError(
                f"无效的练习类型: '{value}'，"
                f"有效值: add(加法), sub(减法), mix(混合)"
            )

        # 统一转为简写
        type_map = {
            'addition': 'add',
            'subtraction': 'sub',
            'mixed': 'mix'
        }
        return type_map.get(value, value)

    @classmethod
    def validate_filename(cls, filename: str) -> str:
        """
        验证文件名安全性。

        防止路径遍历攻击和不安全字符。

        参数：
            filename: 文件名

        返回：
            str: 验证后的文件名

        异常：
            ValueError: 文件名不安全
        """
        if not filename:
            raise ValueError("文件名不能为空")

        # 去除路径分隔符（防止目录遍历）
        basename = os.path.basename(filename)

        # 检查长度
        if len(basename) > 255:
            raise ValueError(f"文件名过长: {len(basename)}字符")

        # 检查合法字符
        if not cls.FILENAME_SAFE_PATTERN.match(basename):
            raise ValueError(f"文件名包含不安全字符: '{basename}'")

        return basename

    @classmethod
    def validate_csv_row(cls, row: List[str], expected_columns: int) -> bool:
        """
        验证CSV行格式。

        使用正则表达式匹配CSV行模式。

        参数：
            row: CSV行数据
            expected_columns: 期望的列数

        返回：
            bool: 是否有效
        """
        if not row:
            return False

        # 检查列数
        if len(row) < expected_columns:
            return False

        # 使用正则检查第一列是否为数字（题号）
        if row[0] and not cls.INTEGER_PATTERN.match(row[0].strip()):
            return False

        # 使用正则验证前几列的基本格式
        row_str = ','.join(str(cell) for cell in row[:4])
        if not cls.CSV_ROW_PATTERN.match(row_str):
            return False

        return True

    @classmethod
    def validate_math_result(cls, operand1: int, operator: str,
                             operand2: int, result: int) -> bool:
        """
        验证数学表达式的结果是否正确。

        契约：
            前置条件：operand1, operand2, result均为整数，operator为合法运算符
            后置条件：返回值表示结果是否正确

        参数：
            operand1: 操作数1
            operator: 运算符
            operand2: 操作数2
            result: 声称的结果

        返回：
            bool: 结果是否正确
        """
        # 前置条件检查
        assert isinstance(operand1, int), "前置条件失败：operand1必须是整数"
        assert isinstance(operand2, int), "前置条件失败：operand2必须是整数"
        assert isinstance(result, int), "前置条件失败：result必须是整数"
        assert operator in ('+', '-'), f"前置条件失败：无效运算符 '{operator}'"

        # 计算正确答案
        if operator == '+':
            expected = operand1 + operand2
        else:
            expected = operand1 - operand2

        return expected == result

    @classmethod
    def validate_all(cls, data: dict) -> Tuple[bool, List[str]]:
        """
        批量验证输入数据的综合方法。

        参数：
            data: 包含各类数据的字典

        返回：
            Tuple[bool, List[str]]: (是否全部通过, 错误消息列表)
        """
        errors = []

        # 验证操作数
        for key in ('operand1', 'operand2'):
            if key in data:
                try:
                    data[key] = cls.validate_operand(data[key], key)
                except ValueError as e:
                    errors.append(str(e))

        # 验证运算符
        if 'operator' in data:
            try:
                data['operator'] = cls.validate_operator(data['operator'])
            except ValueError as e:
                errors.append(str(e))

        # 验证题目数量
        if 'count' in data:
            try:
                data['count'] = cls.validate_question_count(data['count'])
            except ValueError as e:
                errors.append(str(e))

        # 验证答案
        if 'answer' in data:
            try:
                data['answer'] = cls.validate_answer_format(data['answer'])
            except ValueError as e:
                errors.append(str(e))

        return (len(errors) == 0, errors)
