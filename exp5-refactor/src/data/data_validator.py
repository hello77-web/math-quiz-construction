# -*- coding: utf-8 -*-
"""数据验证器（防御性编程 + 正则表达式）"""

import re
from typing import Any


class DataValidator:
    """数据验证工具类"""

    OPERAND_MIN, OPERAND_MAX = 0, 100
    QUESTION_COUNT_MIN, QUESTION_COUNT_MAX = 1, 200
    OPERATOR_PATTERN = re.compile(r'^[+\-]$')
    INTEGER_PATTERN = re.compile(r'^[\-]?\d+$')

    @classmethod
    def validate_operand(cls, value: Any, name: str = "操作数") -> int:
        if isinstance(value, str):
            if not cls.INTEGER_PATTERN.match(value.strip()):
                raise ValueError(f"{name}格式无效: '{value}'")
            value = int(value.strip())
        if not isinstance(value, int):
            raise ValueError(f"{name}类型错误")
        if not (cls.OPERAND_MIN <= value <= cls.OPERAND_MAX):
            raise ValueError(f"{name}超出范围[{cls.OPERAND_MIN},{cls.OPERAND_MAX}]")
        return value

    @classmethod
    def validate_operator(cls, value: str) -> str:
        value = value.strip() if isinstance(value, str) else str(value)
        if not cls.OPERATOR_PATTERN.match(value):
            raise ValueError(f"无效运算符: '{value}'，只支持 '+' 和 '-'")
        return value

    @classmethod
    def validate_question_count(cls, value: Any) -> int:
        if isinstance(value, str):
            if not cls.INTEGER_PATTERN.match(value.strip()):
                raise ValueError("题目数量格式无效")
            value = int(value.strip())
        if not (cls.QUESTION_COUNT_MIN <= value <= cls.QUESTION_COUNT_MAX):
            raise ValueError(f"题目数量超出范围[{cls.QUESTION_COUNT_MIN},{cls.QUESTION_COUNT_MAX}]")
        return value

    @classmethod
    def validate_exercise_type(cls, value: str) -> str:
        value = value.strip().lower() if isinstance(value, str) else str(value)
        valid_types = ('add', 'sub', 'mix', 'addition', 'subtraction', 'mixed')
        if value not in valid_types:
            raise ValueError(f"无效练习类型: '{value}'，有效值: add, sub, mix")
        type_map = {'addition': 'add', 'subtraction': 'sub', 'mixed': 'mix'}
        return type_map.get(value, value)

    @classmethod
    def validate_answer_format(cls, value: Any) -> int:
        if isinstance(value, str):
            value = value.strip()
            if not cls.INTEGER_PATTERN.match(value):
                raise ValueError("答案格式无效")
            return int(value)
        if isinstance(value, (int, float)):
            return int(value)
        raise ValueError("答案类型无效")
