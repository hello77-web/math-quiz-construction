# -*- coding: utf-8 -*-
"""
实验1：模块化软件构造 - 题目生成器模块

本模块负责生成100以内的加减法口算题。
采用模块化编程思想，将功能分解为多个单一职责的函数。
"""

import random
from typing import List, Dict


def generate_question() -> Dict:
    """
    生成单道口算题。

    功能：
        - 随机选择加法或减法
        - 加法：两个操作数随机生成，确保和不大于100
        - 减法：被减数随机生成，减数不大于被减数，确保差不小于0

    返回：
        dict: {
            'operand1': int,    # 第一个操作数
            'operand2': int,    # 第二个操作数
            'operator': str,    # 运算符 '+' 或 '-'
            'answer': int       # 计算结果
        }
    """
    # 随机选择运算符：0表示加法，1表示减法
    is_addition = random.choice([True, False])

    if is_addition:
        # 加法：确保和 ≤ 100
        # 操作数1范围 [0, 100]，操作数2范围 [0, 100 - 操作数1]
        operand1 = random.randint(0, 100)
        operand2 = random.randint(0, 100 - operand1)
        answer = operand1 + operand2
        operator = '+'
    else:
        # 减法：确保差 ≥ 0
        # 被减数范围 [0, 100]，减数范围 [0, 被减数]
        operand1 = random.randint(0, 100)
        operand2 = random.randint(0, operand1)
        answer = operand1 - operand2
        operator = '-'

    return {
        'operand1': operand1,
        'operand2': operand2,
        'operator': operator,
        'answer': answer
    }


def is_duplicate(question: Dict, existing: List[Dict]) -> bool:
    """
    检查题目是否与已有题目重复。

    判断重复的标准：
        - 相同的运算符、相同的两个操作数（顺序无关）视为重复
        - 例如 "3 + 5" 与 "5 + 3" 视为同一道题
        - 例如 "5 - 2" 与 "2 - 5" 不同（因为运算结果不同）

    参数：
        question: 待检查的题目
        existing: 已有题目列表

    返回：
        bool: True表示重复，False表示不重复
    """
    for q in existing:
        # 运算符必须相同
        if q['operator'] != question['operator']:
            continue

        # 加法满足交换律，所以两个操作数顺序无关
        if question['operator'] == '+':
            same_values = (
                (q['operand1'] == question['operand1'] and q['operand2'] == question['operand2']) or
                (q['operand1'] == question['operand2'] and q['operand2'] == question['operand1'])
            )
        else:
            # 减法不满足交换律，操作数顺序必须一致
            same_values = (
                q['operand1'] == question['operand1'] and q['operand2'] == question['operand2']
            )

        if same_values:
            return True

    return False


def ensure_no_duplicates(questions: List[Dict]) -> List[Dict]:
    """
    确保题目列表中没有重复题目。

    参数：
        questions: 可能包含重复的题目列表

    返回：
        list[dict]: 去重后的题目列表
    """
    unique = []
    for q in questions:
        if not is_duplicate(q, unique):
            unique.append(q)
    return unique


def generate_exercise(count: int = 50) -> List[Dict]:
    """
    生成一套无重复的口算练习题。

    功能：
        - 生成指定数量的题目
        - 确保无重复题目
        - 如果生成的题目不足（有重复被跳过），则继续生成直到达到目标数量

    参数：
        count: 题目数量，默认50

    返回：
        list[dict]: 题目列表，每个元素为generate_question()的返回值

    注意：
        - 由于100以内加减法的题目空间足够大（约5000+道不同题目），
          生成50道不重复题目在理论上总是可行的
    """
    questions = []
    # 最大尝试次数，防止极端情况下死循环
    max_attempts = count * 10
    attempts = 0

    while len(questions) < count and attempts < max_attempts:
        q = generate_question()
        if not is_duplicate(q, questions):
            questions.append(q)
        attempts += 1

    # 如果因为尝试次数限制没能达到目标数量，通过确保函数来去重
    if len(questions) < count:
        # 补充生成
        while len(questions) < count:
            q = generate_question()
            if not is_duplicate(q, questions):
                questions.append(q)

    return questions
