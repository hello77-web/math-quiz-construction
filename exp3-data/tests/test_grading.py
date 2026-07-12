# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - 判题打分单元测试

测试判题服务、结果计算等相关功能。
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.model import Question, Answer, ExerciseResult
from src.service import GradingService


class TestAnswerModel(unittest.TestCase):
    """Answer模型单元测试"""

    def test_correct_answer(self):
        """测试正确答案判断"""
        q = Question(3, 5, '+')
        a = Answer(q, 8)
        self.assertTrue(a.is_correct)
        self.assertEqual(a.correct_answer, 8)

    def test_wrong_answer(self):
        """测试错误答案判断"""
        q = Question(20, 15, '-')
        a = Answer(q, 3)  # 正确答案是5
        self.assertFalse(a.is_correct)

    def test_to_dict(self):
        """测试Answer转字典"""
        q = Question(7, 8, '+')
        a = Answer(q, 15)
        d = a.to_dict()
        self.assertEqual(d['operand1'], 7)
        self.assertEqual(d['operator'], '+')
        self.assertEqual(d['user_answer'], 15)
        self.assertTrue(d['is_correct'])


class TestExerciseResultModel(unittest.TestCase):
    """ExerciseResult模型单元测试"""

    def test_statistics(self):
        """测试统计计算"""
        q1 = Question(3, 5, '+')
        q2 = Question(12, 7, '-')
        q3 = Question(25, 10, '+')
        answers = [
            Answer(q1, 8),     # 对
            Answer(q2, 20),    # 错（正确答案是5）
            Answer(q3, 35),    # 对
        ]
        result = ExerciseResult(answers)

        self.assertEqual(result.total, 3)
        self.assertEqual(result.correct_count, 2)
        self.assertEqual(result.wrong_count, 1)
        self.assertAlmostEqual(result.score, 66.7, delta=0.1)

    def test_grade_evaluation(self):
        """测试等级评定"""
        test_cases = [
            (100, '优秀'), (95, '优秀'), (90, '优秀'),
            (85, '良好'), (80, '良好'),
            (75, '中等'), (70, '中等'),
            (65, '及格'), (60, '及格'),
            (50, '不及格'), (0, '不及格'),
        ]
        for score, expected_grade in test_cases:
            with self.subTest(score=score):
                # 构造对应分数的结果
                total = 20
                correct = max(0, min(total, int(round(score / 100 * total))))
                q = Question(3, 5, '+')
                answers = [Answer(q, 8) if i < correct else Answer(q, 99)
                          for i in range(total)]
                result = ExerciseResult(answers)
                self.assertEqual(result.get_grade(), expected_grade)

    def test_wrong_answers_list(self):
        """测试错误题目列表"""
        q1 = Question(3, 5, '+')
        q2 = Question(10, 6, '-')
        answers = [Answer(q1, 99), Answer(q2, 4)]
        result = ExerciseResult(answers)

        wrong = result.get_wrong_answers()
        self.assertEqual(len(wrong), 1)
        self.assertEqual(wrong[0].question.operator, '+')

    def test_to_dict(self):
        """测试ExerciseResult转字典"""
        q = Question(5, 4, '+')
        answers = [Answer(q, 9)]
        result = ExerciseResult(answers)
        d = result.to_dict()

        self.assertEqual(d['total'], 1)
        self.assertEqual(d['correct_count'], 1)
        self.assertEqual(d['score'], 100.0)
        self.assertTrue(d['is_perfect'])
        self.assertEqual(len(d['answers']), 1)

    def test_assert_contract(self):
        """测试后置条件断言"""
        q1 = Question(3, 5, '+')
        q2 = Question(10, 3, '-')
        answers = [Answer(q1, 8), Answer(q2, 7)]
        result = ExerciseResult(answers)

        # 测试后置条件
        self.assertTrue(0 <= result.score <= 100)
        self.assertEqual(result.total, len(answers))
        self.assertEqual(result.correct_count + result.wrong_count, result.total)


class TestQuestionContract(unittest.TestCase):
    """Question契约式编程测试"""

    def test_precondition_operand1(self):
        """测试操作数1前置条件"""
        with self.assertRaises(AssertionError):
            Question(-1, 5, '+')

    def test_precondition_operand2(self):
        """测试操作数2前置条件"""
        with self.assertRaises(AssertionError):
            Question(3, -5, '+')

    def test_precondition_operator(self):
        """测试运算符前置条件"""
        with self.assertRaises(AssertionError):
            Question(3, 5, '*')

    def test_postcondition_addition(self):
        """测试加法后置条件 - 答案正确性"""
        q = Question(3, 5, '+')
        self.assertEqual(q.answer, 8)

    def test_postcondition_subtraction(self):
        """测试减法后置条件 - 答案正确性"""
        q = Question(10, 3, '-')
        self.assertEqual(q.answer, 7)


class TestGradingEdgeCases(unittest.TestCase):
    """判题边界情况测试"""

    def setUp(self):
        self.service = GradingService()

    def test_single_question(self):
        """测试单道题判题"""
        questions = [Question(3, 5, '+')]
        user_answers = [8]
        result, answers = self.service.grade(questions, user_answers)
        self.assertEqual(result.total, 1)
        self.assertEqual(result.score, 100.0)

    def test_large_numbers(self):
        """测试大数字"""
        questions = [Question(50, 50, '+')]
        user_answers = [100]
        result, answers = self.service.grade(questions, user_answers)
        self.assertTrue(result.is_perfect)

    def test_zero_operand(self):
        """测试零操作数"""
        questions = [Question(0, 5, '+'), Question(5, 0, '-')]
        user_answers = [5, 5]
        result, answers = self.service.grade(questions, user_answers)
        self.assertEqual(result.correct_count, 2)


if __name__ == '__main__':
    unittest.main()
