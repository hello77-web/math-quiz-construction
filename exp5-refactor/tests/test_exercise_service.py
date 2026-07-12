# -*- coding: utf-8 -*-
"""
实验5：TDD测试 - 练习题服务测试

TDD流程：
    1. 先写测试（定义期望行为）
    2. 运行测试（验证失败）
    3. 写实现代码（使测试通过）
    4. 重构代码（保持测试通过）
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import unittest
from src.model.generate_request import GenerateRequest
from src.strategy.operation_type import OperationType
from src.service.exercise_service import ExerciseService


class TestExerciseService(unittest.TestCase):
    """练习题服务测试"""

    def setUp(self):
        self.service = ExerciseService()

    def test_generate_addition_exercise(self):
        """测试生成加法练习"""
        request = GenerateRequest(count=10, op_type=OperationType.ADDITION)
        exercise = self.service.generate_exercise(request)

        self.assertEqual(exercise.count, 10)
        # 所有题目都应该是加法
        for question in exercise:
            self.assertEqual(question.operator, '+')

    def test_generate_subtraction_exercise(self):
        """测试生成减法练习"""
        request = GenerateRequest(count=10, op_type=OperationType.SUBTRACTION)
        exercise = self.service.generate_exercise(request)

        self.assertEqual(exercise.count, 10)
        for question in exercise:
            self.assertEqual(question.operator, '-')

    def test_generate_mixed_exercise(self):
        """测试生成混合练习"""
        request = GenerateRequest(count=20, op_type=OperationType.MIXED)
        exercise = self.service.generate_exercise(request)

        self.assertEqual(exercise.count, 20)
        # 混合练习应该包含加法或减法
        operators = {q.operator for q in exercise}
        self.assertTrue(operators.issubset({'+', '-'}))

    def test_generate_exercise_count_validation(self):
        """测试题目数量验证"""
        with self.assertRaises(AssertionError):
            GenerateRequest(count=0, op_type=OperationType.MIXED)
        with self.assertRaises(AssertionError):
            GenerateRequest(count=201, op_type=OperationType.MIXED)

    def test_get_available_types(self):
        """测试获取可用类型列表"""
        types = self.service.get_available_types()
        self.assertIsInstance(types, list)
        self.assertEqual(len(types), 3)  # add, sub, mix

        values = [t['value'] for t in types]
        self.assertIn('add', values)
        self.assertIn('sub', values)
        self.assertIn('mix', values)

    def test_get_type_name(self):
        """测试获取类型名称"""
        self.assertEqual(self.service.get_type_name('add'), '加法练习')
        self.assertEqual(self.service.get_type_name('sub'), '减法练习')
        self.assertEqual(self.service.get_type_name('mix'), '加减混合练习')
        self.assertEqual(self.service.get_type_name('unknown'), '未知类型')

    def test_questions_are_unique(self):
        """测试生成的题目不重复"""
        request = GenerateRequest(count=50, op_type=OperationType.MIXED)
        exercise = self.service.generate_exercise(request)

        questions_list = exercise.get_all()
        unique_set = set(questions_list)
        self.assertEqual(len(questions_list), len(unique_set))


if __name__ == '__main__':
    unittest.main()
