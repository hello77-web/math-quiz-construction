# -*- coding: utf-8 -*-
"""
实验4：用户交互的软件构造 - 交互练习单元测试

测试交互练习服务、练习会话等功能。
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.model import Question, Exercise
from src.service import InteractivePracticeService


class TestPracticeSession(unittest.TestCase):
    """练习会话测试（通过 InteractivePracticeService）"""

    def setUp(self):
        self.service = InteractivePracticeService()
        questions = [Question(3, 5, '+'), Question(10, 4, '-'), Question(7, 8, '+')]
        self.session_id = self.service.create_session(Exercise(questions))

    def test_create_session(self):
        """测试创建会话"""
        self.assertIsNotNone(self.session_id)
        self.assertEqual(len(self.session_id), 8)

    def test_get_session_state(self):
        """测试获取会话状态"""
        state = self.service.get_session_state(self.session_id)
        self.assertIsNotNone(state)
        self.assertEqual(state['total'], 3)
        self.assertEqual(state['current_index'], 0)
        self.assertFalse(state['is_finished'])
        self.assertIsNotNone(state['current_question'])
        self.assertEqual(state['progress'], 0.0)

    def test_submit_correct_answer(self):
        """测试提交正确答案"""
        answer, session = self.service.submit_answer(self.session_id, 8)
        self.assertTrue(answer.is_correct)
        self.assertEqual(session.correct_count, 1)
        self.assertEqual(session.wrong_count, 0)

    def test_submit_wrong_answer(self):
        """测试提交错误答案"""
        answer, session = self.service.submit_answer(self.session_id, 99)
        self.assertFalse(answer.is_correct)
        self.assertEqual(session.correct_count, 0)
        self.assertEqual(session.wrong_count, 1)

    def test_complete_all_questions(self):
        """测试完成所有题目"""
        # 3 + 5 = 8 (对), 10 - 4 = 6 (对), 7 + 8 = 15 (对)
        answers_data = [8, 6, 15]
        for ans in answers_data:
            answer, session = self.service.submit_answer(self.session_id, ans)

        self.assertTrue(session.is_finished)
        self.assertEqual(session.correct_count, 3)
        self.assertEqual(session.progress, 100.0)

    def test_submit_after_finish_raises_error(self):
        """测试完成后再提交抛出断言错误"""
        for ans in [8, 6, 15]:
            self.service.submit_answer(self.session_id, ans)

        with self.assertRaises(AssertionError):
            self.service.submit_answer(self.session_id, 99)

    def test_get_result(self):
        """测试获取练习结果"""
        for ans in [8, 6, 15]:
            self.service.submit_answer(self.session_id, ans)

        result = self.service.get_result(self.session_id)
        self.assertEqual(result.total, 3)
        self.assertEqual(result.correct_count, 3)
        self.assertEqual(result.score, 100.0)
        self.assertTrue(result.is_perfect)

    def test_get_result_with_wrong_answers(self):
        """测试含错误答案的结果"""
        answers_data = [8, 99, 15]  # 第2题(10-4=6)答错
        for ans in answers_data:
            self.service.submit_answer(self.session_id, ans)

        result = self.service.get_result(self.session_id)
        self.assertEqual(result.total, 3)
        self.assertEqual(result.correct_count, 2)
        self.assertEqual(result.wrong_count, 1)
        self.assertAlmostEqual(result.score, 66.7, delta=0.1)

        wrong = result.get_wrong_answers()
        self.assertEqual(len(wrong), 1)
        self.assertEqual(wrong[0].question.operator, '-')

    def test_invalid_session_id(self):
        """测试无效的会话ID"""
        with self.assertRaises(AssertionError):
            self.service.submit_answer('invalid_id', 8)

    def test_remove_session(self):
        """测试移除会话"""
        self.service.remove_session(self.session_id)
        self.assertIsNone(self.service.get_session(self.session_id))

    def test_session_state_progress(self):
        """测试进度更新"""
        # 第1题后进度应为 1/3 ≈ 33.3%
        self.service.submit_answer(self.session_id, 8)
        state = self.service.get_session_state(self.session_id)
        self.assertAlmostEqual(state['progress'], 33.3, delta=0.1)

        # 第2题后进度应为 2/3 ≈ 66.7%
        self.service.submit_answer(self.session_id, 6)
        state = self.service.get_session_state(self.session_id)
        self.assertAlmostEqual(state['progress'], 66.7, delta=0.1)


class TestInteractivePracticeEdgeCases(unittest.TestCase):
    """交互练习边界情况测试"""

    def setUp(self):
        self.service = InteractivePracticeService()

    def test_single_question_session(self):
        """测试单题会话"""
        q = Question(100, 50, '+')
        session_id = self.service.create_session(Exercise([q]))
        answer, session = self.service.submit_answer(session_id, 150)
        self.assertTrue(answer.is_correct)
        self.assertTrue(session.is_finished)

    def test_large_exercise(self):
        """测试大量题目"""
        questions = [Question(i % 100, (i + 1) % 50, '+') for i in range(50)]
        session_id = self.service.create_session(Exercise(questions))
        state = self.service.get_session_state(session_id)
        self.assertEqual(state['total'], 50)

    def test_zero_answer(self):
        """测试答案为0"""
        q = Question(5, 5, '-')
        session_id = self.service.create_session(Exercise([q]))
        answer, session = self.service.submit_answer(session_id, 0)
        self.assertTrue(answer.is_correct)

    def test_negative_answer_handling(self):
        """测试负数答案"""
        q = Question(3, 5, '+')
        session_id = self.service.create_session(Exercise([q]))
        answer, session = self.service.submit_answer(session_id, -2)
        self.assertFalse(answer.is_correct)


if __name__ == '__main__':
    unittest.main()
