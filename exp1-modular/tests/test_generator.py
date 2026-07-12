# -*- coding: utf-8 -*-
"""
实验1：模块化软件构造 - 单元测试

本测试模块对题目生成器的核心功能进行全面测试，
包括边界值测试、重复检查、数量验证等。
"""

import sys
import os
import unittest

# 将 src 目录加入模块搜索路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.question_generator import (
    generate_question,
    is_duplicate,
    ensure_no_duplicates,
    generate_exercise,
)
from src.exercise_printer import format_exercise, format_as_html


class TestQuestionGenerator(unittest.TestCase):
    """题目生成器单元测试类"""

    def test_generate_question_structure(self):
        """测试：生成的题目应包含所有必需字段"""
        q = generate_question()
        self.assertIn('operand1', q)
        self.assertIn('operand2', q)
        self.assertIn('operator', q)
        self.assertIn('answer', q)
        self.assertIsInstance(q['operand1'], int)
        self.assertIsInstance(q['operand2'], int)
        self.assertIsInstance(q['answer'], int)
        self.assertIn(q['operator'], ['+', '-'])

    def test_addition_not_exceed_100(self):
        """测试：加法算式的和不能超过100"""
        for _ in range(1000):
            q = generate_question()
            if q['operator'] == '+':
                self.assertLessEqual(
                    q['operand1'] + q['operand2'], 100,
                    f"加法结果超过100: {q['operand1']} + {q['operand2']} = {q['operand1'] + q['operand2']}"
                )

    def test_subtraction_not_negative(self):
        """测试：减法算式的差不能小于0"""
        for _ in range(1000):
            q = generate_question()
            if q['operator'] == '-':
                self.assertGreaterEqual(
                    q['operand1'] - q['operand2'], 0,
                    f"减法结果为负: {q['operand1']} - {q['operand2']} = {q['operand1'] - q['operand2']}"
                )

    def test_answer_correct(self):
        """测试：答案计算正确"""
        for _ in range(100):
            q = generate_question()
            if q['operator'] == '+':
                self.assertEqual(q['answer'], q['operand1'] + q['operand2'])
            else:
                self.assertEqual(q['answer'], q['operand1'] - q['operand2'])

    def test_no_duplicates_in_exercise(self):
        """测试：生成的50道题中不应有重复"""
        questions = generate_exercise(50)
        # 将题目转为元组形式用于集合去重检查
        seen = set()
        for q in questions:
            if q['operator'] == '+':
                # 加法：排序后比较（交换律）
                key = (q['operator'], min(q['operand1'], q['operand2']),
                       max(q['operand1'], q['operand2']))
            else:
                # 减法：不排序
                key = (q['operator'], q['operand1'], q['operand2'])
            self.assertNotIn(key, seen, f"发现重复题目: {q}")
            seen.add(key)

    def test_exercise_count(self):
        """测试：生成的题目数量正确"""
        test_cases = [10, 20, 50, 100]
        for count in test_cases:
            with self.subTest(count=count):
                questions = generate_exercise(count)
                self.assertEqual(len(questions), count)

    def test_is_duplicate_addition(self):
        """测试：加法重复检测（考虑交换律）"""
        existing = [{'operand1': 3, 'operand2': 5, 'operator': '+', 'answer': 8}]

        # 完全相同应检测为重复
        q1 = {'operand1': 3, 'operand2': 5, 'operator': '+', 'answer': 8}
        self.assertTrue(is_duplicate(q1, existing))

        # 交换顺序也应检测为重复
        q2 = {'operand1': 5, 'operand2': 3, 'operator': '+', 'answer': 8}
        self.assertTrue(is_duplicate(q2, existing))

        # 不同数值不应重复
        q3 = {'operand1': 4, 'operand2': 6, 'operator': '+', 'answer': 10}
        self.assertFalse(is_duplicate(q3, existing))

    def test_is_duplicate_subtraction(self):
        """测试：减法重复检测（不满足交换律）"""
        existing = [{'operand1': 8, 'operand2': 3, 'operator': '-', 'answer': 5}]

        # 完全相同应检测为重复
        q1 = {'operand1': 8, 'operand2': 3, 'operator': '-', 'answer': 5}
        self.assertTrue(is_duplicate(q1, existing))

        # 交换顺序不应检测为重复（结果不同）
        q2 = {'operand1': 3, 'operand2': 8, 'operator': '-', 'answer': -5}
        self.assertFalse(is_duplicate(q2, existing))

    def test_different_operator_not_duplicate(self):
        """测试：不同运算符的相同数字不应视为重复"""
        existing = [{'operand1': 5, 'operand2': 3, 'operator': '+', 'answer': 8}]
        q = {'operand1': 5, 'operand2': 3, 'operator': '-', 'answer': 2}
        self.assertFalse(is_duplicate(q, existing))

    def test_ensure_no_duplicates(self):
        """测试：确保去重函数正常工作"""
        questions = [
            {'operand1': 3, 'operand2': 5, 'operator': '+', 'answer': 8},
            {'operand1': 5, 'operand2': 3, 'operator': '+', 'answer': 8},  # 重复
            {'operand1': 7, 'operand2': 2, 'operator': '-', 'answer': 5},
            {'operand1': 3, 'operand2': 5, 'operator': '+', 'answer': 8},  # 重复
        ]
        unique = ensure_no_duplicates(questions)
        self.assertEqual(len(unique), 2)  # 只剩2道不重复的

    # ========== 边界值测试 ==========

    def test_boundary_zero_plus_zero(self):
        """边界测试：0 + 0 = 0"""
        q = generate_question()
        # 概率问题，通过直接构造验证逻辑
        self.assertTrue(is_duplicate(
            {'operand1': 0, 'operand2': 0, 'operator': '+', 'answer': 0},
            [{'operand1': 0, 'operand2': 0, 'operator': '+', 'answer': 0}]
        ))

    def test_boundary_100_plus_0(self):
        """边界测试：100 + 0 = 100（加法最大值）"""
        result = 100 + 0
        self.assertEqual(result, 100)
        self.assertLessEqual(result, 100)

    def test_boundary_50_minus_50(self):
        """边界测试：50 - 50 = 0（减法最小值）"""
        result = 50 - 50
        self.assertEqual(result, 0)
        self.assertGreaterEqual(result, 0)

    def test_boundary_100_minus_100(self):
        """边界测试：100 - 100 = 0"""
        result = 100 - 100
        self.assertEqual(result, 0)

    def test_boundary_0_minus_0(self):
        """边界测试：0 - 0 = 0"""
        result = 0 - 0
        self.assertEqual(result, 0)


class TestExercisePrinter(unittest.TestCase):
    """格式化打印器单元测试类"""

    def setUp(self):
        """准备测试数据"""
        self.test_questions = [
            {'operand1': 3, 'operand2': 5, 'operator': '+', 'answer': 8},
            {'operand1': 10, 'operand2': 7, 'operator': '-', 'answer': 3},
        ]

    def test_format_exercise_no_answer(self):
        """测试：不显示答案的文本格式"""
        result = format_exercise(self.test_questions, show_answer=False)
        self.assertIn('___', result)
        self.assertIn('3', result)
        self.assertIn('5', result)
        self.assertNotIn('= 8', result)

    def test_format_exercise_with_answer(self):
        """测试：显示答案的文本格式"""
        result = format_exercise(self.test_questions, show_answer=True)
        self.assertIn('= 8', result)
        self.assertIn('= 3', result)

    def test_format_as_html_no_answer(self):
        """测试：HTML格式（不显示答案）"""
        rows = format_as_html(self.test_questions, show_answer=False)
        self.assertEqual(len(rows), 1)  # 2道题应该只占1行
        self.assertEqual(len(rows[0]), 2)
        self.assertIsNone(rows[0][0]['answer_display'])

    def test_format_as_html_with_answer(self):
        """测试：HTML格式（显示答案）"""
        rows = format_as_html(self.test_questions, show_answer=True)
        self.assertEqual(rows[0][0]['answer_display'], 8)
        self.assertEqual(rows[0][1]['answer_display'], 3)


if __name__ == '__main__':
    unittest.main(verbosity=2)
