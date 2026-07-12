# -*- coding: utf-8 -*-
"""
实验5：TDD测试 - 服务工厂测试
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import unittest
from src.factory.service_factory import ServiceFactory
from src.service.i_exercise_service import IExerciseService
from src.service.i_grading_service import IGradingService
from src.service.exercise_service import ExerciseService
from src.service.grading_service import GradingService
from src.service.interactive_practice_service import InteractivePracticeService


class TestServiceFactory(unittest.TestCase):
    """服务工厂测试"""

    def setUp(self):
        ServiceFactory.reset()

    def tearDown(self):
        ServiceFactory.reset()

    def test_create_exercise_service(self):
        """测试创建练习题服务"""
        service = ServiceFactory.create_exercise_service()
        self.assertIsNotNone(service)
        self.assertIsInstance(service, ExerciseService)
        self.assertIsInstance(service, IExerciseService)

    def test_create_grading_service(self):
        """测试创建判题服务"""
        service = ServiceFactory.create_grading_service()
        self.assertIsNotNone(service)
        self.assertIsInstance(service, GradingService)
        self.assertIsInstance(service, IGradingService)

    def test_create_practice_service(self):
        """测试创建交互练习服务"""
        service = ServiceFactory.create_practice_service()
        self.assertIsNotNone(service)
        self.assertIsInstance(service, InteractivePracticeService)

    def test_singleton_behavior(self):
        """测试工厂的单例缓存行为"""
        s1 = ServiceFactory.create_exercise_service()
        s2 = ServiceFactory.create_exercise_service()
        self.assertIs(s1, s2)  # 同一实例

    def test_create_all(self):
        """测试一次性创建所有服务"""
        services = ServiceFactory.create_all()
        self.assertIn('exercise_service', services)
        self.assertIn('grading_service', services)
        self.assertIn('practice_service', services)
        self.assertIsInstance(services['exercise_service'], IExerciseService)
        self.assertIsInstance(services['grading_service'], IGradingService)

    def test_reset(self):
        """测试重置后创建新实例"""
        s1 = ServiceFactory.create_exercise_service()
        ServiceFactory.reset()
        s2 = ServiceFactory.create_exercise_service()
        self.assertIsNot(s1, s2)  # 不同实例


if __name__ == '__main__':
    unittest.main()
