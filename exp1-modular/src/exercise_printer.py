# -*- coding: utf-8 -*-
"""
实验1：模块化软件构造 - 格式化打印器模块

本模块负责将生成的题目列表格式化为文本或HTML格式。
"""

from typing import List, Dict


def format_exercise(questions: List[Dict], show_answer: bool = False) -> str:
    """
    将题目列表格式化为纯文本格式。

    格式：
        - 每行显示5道题
        - 题目格式："3 + 5 = 8" 或 "3 + 5 = __"
        - 对齐排列

    参数：
        questions: 题目列表
        show_answer: 是否显示答案，默认False

    返回：
        str: 格式化后的文本字符串
    """
    lines = []
    items_per_line = 5

    for i in range(0, len(questions), items_per_line):
        line_parts = []
        for j in range(i, min(i + items_per_line, len(questions))):
            q = questions[j]
            if show_answer:
                # 显示答案格式："3 + 5 = 8"
                line_parts.append(
                    f"{q['operand1']:>3} {q['operator']} {q['operand2']:<3} = {q['answer']:<4}"
                )
            else:
                # 隐藏答案格式："3 + 5 = __"
                line_parts.append(
                    f"{q['operand1']:>3} {q['operator']} {q['operand2']:<3} = ___"
                )
        lines.append("    ".join(line_parts))

    return "\n".join(lines)


def format_as_html(questions: List[Dict], show_answer: bool = False) -> List[List[Dict]]:
    """
    将题目列表转换为HTML表格数据格式。

    每行5道题，方便前端渲染为表格。

    参数：
        questions: 题目列表
        show_answer: 是否显示答案

    返回：
        list[list[dict]]: 二维列表，每行包含最多5道题的数据
    """
    rows = []
    items_per_line = 5

    for i in range(0, len(questions), items_per_line):
        row = []
        for j in range(i, min(i + items_per_line, len(questions))):
            q = questions[j]
            row.append({
                **q,
                'answer_display': q['answer'] if show_answer else None
            })
        rows.append(row)

    return rows
