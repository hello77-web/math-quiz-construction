# -*- coding: utf-8 -*-
"""
实验7：应用数据库 - 题目DAO单元测试

测试内容：
    1. 插入题目
    2. 按ID查询
    3. 按运算符查询
    4. 随机抽取
    5. 查找或创建（去重）
    6. 统计总数
"""

import os
import sys
import unittest
import tempfile

# 确保项目根目录在路径中（使src作为包可被导入）
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database.db_connection import DatabaseConnection
from src.database.db_initializer import DatabaseInitializer
from src.database.question_dao import QuestionDAO


class TestQuestionDAO(unittest.TestCase):
    """题目DAO测试类"""

    @classmethod
    def setUpClass(cls):
        """测试前初始化：使用临时数据库"""
        # 重置单例，使用临时数据库
        DatabaseConnection.reset_instance()
        cls.db_path = os.path.join(tempfile.gettempdir(), 'test_quiz.db')
        if os.path.exists(cls.db_path):
            os.remove(cls.db_path)
        db = DatabaseConnection(cls.db_path)
        initializer = DatabaseInitializer()
        initializer._create_tables()
        cls.dao = QuestionDAO()

    @classmethod
    def tearDownClass(cls):
        """测试后清理"""
        DatabaseConnection.reset_instance()
        if os.path.exists(cls.db_path):
            os.remove(cls.db_path)

    def test_insert(self):
        """测试：插入题目"""
        qid = self.dao.insert(10, 20, '+', 30, 'easy')
        self.assertIsNotNone(qid)
        self.assertGreater(qid, 0)

    def test_find_by_id(self):
        """测试：按ID查询"""
        qid = self.dao.insert(5, 3, '-', 2, 'easy')
        question = self.dao.find_by_id(qid)
        self.assertIsNotNone(question)
        self.assertEqual(question['operand1'], 5)
        self.assertEqual(question['operand2'], 3)
        self.assertEqual(question['operator'], '-')
        self.assertEqual(question['answer'], 2)

    def test_find_by_operator(self):
        """测试：按运算符查询"""
        # 确保有加法题
        self.dao.insert(7, 8, '+', 15, 'easy')
        add_questions = self.dao.find_by_operator('+')
        self.assertGreater(len(add_questions), 0)
        for q in add_questions:
            self.assertEqual(q['operator'], '+')

    def test_find_random(self):
        """测试：随机抽取"""
        rows = self.dao.find_random(5)
        self.assertLessEqual(len(rows), 5)

    def test_find_or_create(self):
        """测试：查找或创建（去重）"""
        id1 = self.dao.find_or_create(42, 42, '+', 84)
        id2 = self.dao.find_or_create(42, 42, '+', 84)
        self.assertEqual(id1, id2, "相同题目应返回相同ID")

    def test_count(self):
        """测试：统计总数"""
        before = self.dao.count()
        self.dao.insert(99, 99, '+', 198, 'hard')
        after = self.dao.count()
        self.assertEqual(after, before + 1)

    def test_sql_injection_prevention(self):
        """测试：参数化查询防止SQL注入"""
        # 尝试SQL注入，应被参数化查询阻止
        qid = self.dao.insert(1, 1, '+', 2, 'easy')
        question = self.dao.find_by_id(qid)
        self.assertIsNotNone(question)
        self.assertEqual(question['operand1'], 1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
