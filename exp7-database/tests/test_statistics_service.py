# -*- coding: utf-8 -*-
"""
实验7：应用数据库 - 统计分析服务单元测试

测试内容：
    1. 错误率统计
    2. 学生成绩排名
    3. 班级平均分统计
    4. 运算类型正确率对比
    5. 系统概览
"""

import os
import sys
import unittest
import tempfile

# 确保项目根目录在路径中（使src作为包可被导入）
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.database.db_connection import DatabaseConnection
from src.database.db_initializer import DatabaseInitializer
from src.database.student_dao import StudentDAO
from src.database.question_dao import QuestionDAO
from src.database.answer_dao import AnswerDAO
from src.database.result_dao import ResultDAO
from src.service.statistics_service import StatisticsService


class TestStatisticsService(unittest.TestCase):
    """统计分析服务测试类"""

    @classmethod
    def setUpClass(cls):
        """测试前初始化：使用临时数据库并插入测试数据"""
        DatabaseConnection.reset_instance()
        cls.db_path = os.path.join(tempfile.gettempdir(), 'test_stats.db')
        if os.path.exists(cls.db_path):
            os.remove(cls.db_path)
        db = DatabaseConnection(cls.db_path)
        initializer = DatabaseInitializer()
        initializer._create_tables()

        # 插入测试学生
        cls.student_dao = StudentDAO()
        cls.sid1 = cls.student_dao.insert('测试学生A', '一班')
        cls.sid2 = cls.student_dao.insert('测试学生B', '二班')

        # 插入测试题目
        cls.question_dao = QuestionDAO()
        cls.qid1 = cls.question_dao.insert(10, 20, '+', 30, 'easy')
        cls.qid2 = cls.question_dao.insert(50, 25, '-', 25, 'medium')
        cls.qid3 = cls.question_dao.insert(15, 5, '-', 10, 'easy')

        # 插入答题记录
        cls.answer_dao = AnswerDAO()
        # 学生A：答对2题，答错1题
        cls.answer_dao.insert(cls.sid1, cls.qid1, 30, True)   # 正确
        cls.answer_dao.insert(cls.sid1, cls.qid2, 25, True)   # 正确
        cls.answer_dao.insert(cls.sid1, cls.qid3, 12, False)  # 错误
        # 学生B：答对1题，答错1题
        cls.answer_dao.insert(cls.sid2, cls.qid1, 30, True)   # 正确
        cls.answer_dao.insert(cls.sid2, cls.qid3, 11, False)  # 错误

        # 插入练习结果
        cls.result_dao = ResultDAO()
        cls.result_dao.insert(cls.sid1, None, 66.7, 3)
        cls.result_dao.insert(cls.sid2, None, 50.0, 2)

        cls.service = StatisticsService()

    @classmethod
    def tearDownClass(cls):
        """测试后清理"""
        DatabaseConnection.reset_instance()
        if os.path.exists(cls.db_path):
            os.remove(cls.db_path)

    def test_get_high_error_questions(self):
        """测试：错误率统计"""
        data = self.service.get_high_error_questions(limit=10)
        self.assertGreater(len(data), 0, "应有错误率统计数据")
        # qid3被答错2次（共2次），错误率应为100%
        q3_data = [d for d in data if d['id'] == self.qid3]
        if q3_data:
            self.assertEqual(q3_data[0]['error_rate'], 100.0)

    def test_get_student_ranking(self):
        """测试：学生成绩排名"""
        data = self.service.get_student_ranking()
        self.assertGreater(len(data), 0, "应有排名数据")
        # 学生A平均分应高于学生B
        a_data = [d for d in data if d['id'] == self.sid1]
        b_data = [d for d in data if d['id'] == self.sid2]
        if a_data and b_data and a_data[0]['avg_score'] and b_data[0]['avg_score']:
            self.assertGreater(a_data[0]['avg_score'], b_data[0]['avg_score'])

    def test_get_class_stats(self):
        """测试：班级平均分统计"""
        data = self.service.get_class_stats()
        self.assertGreater(len(data), 0, "应有班级统计数据")
        # 应包含一班和二班
        class_names = [d['class_name'] for d in data]
        self.assertIn('一班', class_names)
        self.assertIn('二班', class_names)

    def test_get_operator_accuracy(self):
        """测试：运算类型正确率对比"""
        data = self.service.get_operator_accuracy()
        self.assertGreater(len(data), 0, "应有运算类型统计数据")
        # 应包含'+'和'-'两种
        operators = [d['operator'] for d in data]
        self.assertIn('+', operators)
        self.assertIn('-', operators)

    def test_get_overview(self):
        """测试：系统概览"""
        overview = self.service.get_overview()
        self.assertGreater(overview['student_count'], 0)
        self.assertGreater(overview['question_count'], 0)
        self.assertGreater(overview['answer_count'], 0)
        self.assertGreater(overview['result_count'], 0)

    def test_get_student_trend(self):
        """测试：学生成绩趋势"""
        trend = self.service.get_student_trend(self.sid1)
        self.assertGreater(len(trend), 0, "学生A应有成绩趋势数据")
        # 趋势应按时间升序
        for i in range(1, len(trend)):
            self.assertLessEqual(trend[i-1]['completed_at'], trend[i]['completed_at'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
