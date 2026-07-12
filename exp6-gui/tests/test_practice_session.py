# -*- coding: utf-8 -*-
"""
实验6：GUI软件构造 - 练习会话测试

测试PracticeSession的观察者模式功能：
    - 注册/注销观察者
    - 事件通知
    - 答题状态管理
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import unittest
from src.model.question import Question
from src.model.exercise import Exercise
from src.observer.subject import Subject, EventType
from src.observer.observer import Observer
from src.service.practice_session import PracticeSession


class MockObserver(Observer):
    """测试用模拟观察者"""

    def __init__(self, name: str):
        self.name = name
        self.events = []  # 记录收到的事件

    def update(self, event_type: str, data):
        """记录收到的事件"""
        self.events.append({
            'event_type': event_type,
            'data': data
        })


class TestSubject(unittest.TestCase):
    """测试被观察者基类"""

    def setUp(self):
        self.subject = Subject()
        self.observer1 = MockObserver("observer1")
        self.observer2 = MockObserver("observer2")

    def test_attach_observer(self):
        """测试注册观察者"""
        self.subject.attach(self.observer1)
        self.assertEqual(self.subject.observer_count, 1)

    def test_attach_duplicate(self):
        """测试重复注册同一观察者"""
        self.subject.attach(self.observer1)
        self.subject.attach(self.observer1)
        self.assertEqual(self.subject.observer_count, 1)

    def test_detach_observer(self):
        """测试注销观察者"""
        self.subject.attach(self.observer1)
        self.subject.detach(self.observer1)
        self.assertEqual(self.subject.observer_count, 0)

    def test_notify_all(self):
        """测试通知所有观察者"""
        self.subject.attach(self.observer1)
        self.subject.attach(self.observer2)
        self.subject.notify("test_event", {"key": "value"})

        self.assertEqual(len(self.observer1.events), 1)
        self.assertEqual(len(self.observer2.events), 1)
        self.assertEqual(self.observer1.events[0]['event_type'], "test_event")


class TestPracticeSession(unittest.TestCase):
    """测试练习会话（被观察者）"""

    def setUp(self):
        questions = [
            Question(3, 5, '+'),   # 8
            Question(10, 4, '-'),  # 6
            Question(7, 8, '+'),   # 15
        ]
        self.exercise = Exercise(questions)
        self.session = PracticeSession(self.exercise)
        self.observer = MockObserver("test_observer")
        self.session.attach(self.observer)

    def test_initial_state(self):
        """测试初始状态"""
        self.assertEqual(self.session.total, 3)
        self.assertEqual(self.session.current_index, 0)
        self.assertFalse(self.session.is_finished)

    def test_submit_correct_answer(self):
        """测试提交正确答案"""
        answer = self.session.submit_answer(8)

        self.assertTrue(answer.is_correct)
        self.assertEqual(self.session.correct_count, 1)
        self.assertEqual(self.session.wrong_count, 0)
        self.assertEqual(self.session.current_index, 1)

    def test_submit_wrong_answer(self):
        """测试提交错误答案"""
        answer = self.session.submit_answer(99)

        self.assertFalse(answer.is_correct)
        self.assertEqual(self.session.correct_count, 0)
        self.assertEqual(self.session.wrong_count, 1)

    def test_observer_notified_on_submit(self):
        """测试提交答案后观察者收到通知"""
        self.session.submit_answer(8)

        # 应该收到 ANSWER_SUBMITTED 和 ANSWER_CORRECT 两个事件
        event_types = [e['event_type'] for e in self.observer.events]
        self.assertIn(EventType.ANSWER_SUBMITTED, event_types)
        self.assertIn(EventType.ANSWER_CORRECT, event_types)

    def test_observer_notified_wrong(self):
        """测试提交错误答案后收到ANSWER_WRONG事件"""
        self.session.submit_answer(99)

        event_types = [e['event_type'] for e in self.observer.events]
        self.assertIn(EventType.ANSWER_WRONG, event_types)
        self.assertNotIn(EventType.ANSWER_CORRECT, event_types)

    def test_observer_notified_complete(self):
        """测试完成所有题目后收到PRACTICE_COMPLETE事件"""
        self.session.submit_answer(8)   # 正确
        self.session.submit_answer(6)   # 正确
        self.session.submit_answer(15)  # 正确

        self.assertTrue(self.session.is_finished)
        event_types = [e['event_type'] for e in self.observer.events]
        self.assertIn(EventType.PRACTICE_COMPLETE, event_types)

    def test_progress(self):
        """测试进度计算"""
        self.assertEqual(self.session.progress, 0.0)
        self.session.submit_answer(8)
        self.assertAlmostEqual(self.session.progress, 33.3, places=1)

    def test_get_result(self):
        """测试获取结果"""
        self.session.submit_answer(8)   # 正确
        self.session.submit_answer(99)  # 错误
        self.session.submit_answer(15)  # 正确

        result = self.session.get_result()
        self.assertEqual(result.total, 3)
        self.assertEqual(result.correct_count, 2)
        self.assertEqual(result.wrong_count, 1)

    def test_detach_observer(self):
        """测试注销观察者后不再收到通知"""
        self.session.detach(self.observer)
        self.session.submit_answer(8)

        # 注销后不应收到事件
        self.assertEqual(len(self.observer.events), 0)


if __name__ == '__main__':
    unittest.main()
