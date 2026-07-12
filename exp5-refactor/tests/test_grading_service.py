# -*- coding: utf-8 -*-
"""
实验5：TDD测试 - 判题服务测试
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import unittest
from src.model.question import Question
from src.service.grading_service import GradingService


class TestGradingService(unittest.TestCase):
    """判题服务测试"""

    def setUp(self):
        self.service = GradingService()

    def test_grade_all_correct(self):
        """测试全部正确"""
        questions = [
            Question(3, 5, '+'),
            Question(10, 4, '-'),
            Question(7, 8, '+'),
        ]
        user_answers = [8, 6, 15]

        result, answers = self.service.grade(questions, user_answers)

        self.assertEqual(result.total, 3)
        self.assertEqual(result.correct_count, 3)
        self.assertEqual(result.wrong_count, 0)
        self.assertEqual(result.score, 100.0)
        self.assertTrue(result.is_perfect)

    def test_grade_all_wrong(self):
        """测试全部错误"""
        questions = [
            Question(3, 5, '+'),
            Question(10, 4, '-'),
        ]
        user_answers = [99, 99]

        result, answers = self.service.grade(questions, user_answers)

        self.assertEqual(result.total, 2)
        self.assertEqual(result.correct_count, 0)
        self.assertEqual(result.wrong_count, 2)
        self.assertEqual(result.score, 0.0)

    def test_grade_partial_correct(self):
        """测试部分正确"""
        questions = [
            Question(3, 5, '+'),   # 正确答案8
            Question(10, 4, '-'),  # 正确答案6
            Question(7, 8, '+'),   # 正确答案15
            Question(20, 5, '-'),  # 正确答案15
        ]
        user_answers = [8, 6, 99, 15]  # 前两个和最后一个正确

        result, answers = self.service.grade(questions, user_answers)

        self.assertEqual(result.total, 4)
        self.assertEqual(result.correct_count, 3)
        self.assertEqual(result.wrong_count, 1)
        self.assertEqual(result.score, 75.0)

    def test_grade_count_mismatch(self):
        """测试题目数与答案数不匹配"""
        questions = [Question(1, 2, '+')]
        user_answers = [3, 4]

        with self.assertRaises(AssertionError):
            self.service.grade(questions, user_answers)

    def test_grade_empty_questions(self):
        """测试空题目列表"""
        with self.assertRaises(AssertionError):
            self.service.grade([], [])

    def test_grade_string_answers(self):
        """测试字符串格式的答案"""
        questions = [Question(3, 5, '+')]
        user_answers = ['8']

        result, answers = self.service.grade(questions, user_answers)
        self.assertEqual(result.correct_count, 1)

    def test_grade_with_invalid_answer(self):
        """测试无效答案（容错处理）"""
        questions = [Question(3, 5, '+')]
        user_answers = ['abc']

        result, answers = self.service.grade(questions, user_answers)
        self.assertEqual(result.correct_count, 0)

    def test_save_result_to_csv(self):
        """测试保存结果到CSV"""
        import tempfile
        questions = [Question(3, 5, '+')]
        user_answers = [8]
        result, _ = self.service.grade(questions, user_answers)

        temp_dir = tempfile.mkdtemp()
        filepath = self.service.save_result_to_csv(result, temp_dir)

        self.assertTrue(os.path.exists(filepath))
        self.assertTrue(filepath.endswith('.csv'))


if __name__ == '__main__':
    unittest.main()
