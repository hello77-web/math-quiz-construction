# -*- coding: utf-8 -*-
"""
实验8：基于复用的软件构造 - 导出器工厂单元测试

测试内容：
    1. 创建Word导出器
    2. 创建CSV导出器
    3. 创建HTML导出器
    4. 不支持的格式抛出异常
    5. 获取支持的格式列表
    6. 注册新导出器
    7. 实际导出文件
"""

import os
import sys
import unittest
import tempfile

# 确保项目根目录在路径中（使src作为包可被导入）
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.factory.exporter_factory import ExporterFactory
from src.exporter.exercise_exporter import ExerciseExporter
from src.exporter.word_exporter import WordExporter
from src.exporter.csv_exporter import CsvExporter
from src.exporter.html_exporter import HtmlExporter
from src.model.exercise import Exercise
from src.model.question import Question


class TestExporterFactory(unittest.TestCase):
    """导出器工厂测试类"""

    def setUp(self):
        """创建测试用Exercise"""
        questions = [
            Question(15, 23, '+'),
            Question(50, 25, '-'),
            Question(7, 8, '+'),
            Question(30, 12, '-'),
        ]
        self.exercise = Exercise(questions, exercise_type='mixed')

    def test_create_word_exporter(self):
        """测试：创建Word导出器"""
        exporter = ExporterFactory.create_exporter('word')
        self.assertIsInstance(exporter, WordExporter)
        self.assertIsInstance(exporter, ExerciseExporter)
        self.assertEqual(exporter.get_format(), 'word')
        self.assertEqual(exporter.get_file_extension(), '.docx')

    def test_create_csv_exporter(self):
        """测试：创建CSV导出器"""
        exporter = ExporterFactory.create_exporter('csv')
        self.assertIsInstance(exporter, CsvExporter)
        self.assertEqual(exporter.get_format(), 'csv')
        self.assertEqual(exporter.get_file_extension(), '.csv')

    def test_create_html_exporter(self):
        """测试：创建HTML导出器"""
        exporter = ExporterFactory.create_exporter('html')
        self.assertIsInstance(exporter, HtmlExporter)
        self.assertEqual(exporter.get_format(), 'html')
        self.assertEqual(exporter.get_file_extension(), '.html')

    def test_create_case_insensitive(self):
        """测试：格式名称大小写不敏感"""
        exporter = ExporterFactory.create_exporter('WORD')
        self.assertIsInstance(exporter, WordExporter)
        exporter = ExporterFactory.create_exporter(' Csv ')
        self.assertIsInstance(exporter, CsvExporter)

    def test_unsupported_format(self):
        """测试：不支持的格式抛出异常"""
        with self.assertRaises(ValueError):
            ExporterFactory.create_exporter('pdf')

        with self.assertRaises(ValueError):
            ExporterFactory.create_exporter('')

    def test_get_supported_formats(self):
        """测试：获取支持的格式列表"""
        formats = ExporterFactory.get_supported_formats()
        self.assertGreaterEqual(len(formats), 3)
        format_values = [f['value'] for f in formats]
        self.assertIn('word', format_values)
        self.assertIn('csv', format_values)
        self.assertIn('html', format_values)

    def test_register_exporter(self):
        """测试：注册新导出器"""

        # 创建自定义导出器
        class TxtExporter(ExerciseExporter):
            def export(self, exercise, file_path):
                with open(file_path, 'w', encoding='utf-8') as f:
                    for q in exercise:
                        f.write(f"{q.operand1} {q.operator} {q.operand2} = {q.answer}\n")
                return file_path

            def get_format(self):
                return 'txt'

            def get_file_extension(self):
                return '.txt'

        ExporterFactory.register_exporter('txt', TxtExporter)
        exporter = ExporterFactory.create_exporter('txt')
        self.assertIsInstance(exporter, TxtExporter)

    def test_export_word(self):
        """测试：实际导出Word文件"""
        exporter = ExporterFactory.create_exporter('word')
        filepath = os.path.join(tempfile.gettempdir(), 'test_export.docx')
        result = exporter.export(self.exercise, filepath)

        self.assertTrue(os.path.exists(result))
        self.assertGreater(os.path.getsize(result), 0)
        os.remove(filepath)

    def test_export_csv(self):
        """测试：实际导出CSV文件"""
        exporter = ExporterFactory.create_exporter('csv')
        filepath = os.path.join(tempfile.gettempdir(), 'test_export.csv')
        result = exporter.export(self.exercise, filepath)

        self.assertTrue(os.path.exists(result))
        self.assertGreater(os.path.getsize(result), 0)
        os.remove(filepath)

    def test_export_html(self):
        """测试：实际导出HTML文件"""
        exporter = ExporterFactory.create_exporter('html')
        filepath = os.path.join(tempfile.gettempdir(), 'test_export.html')
        result = exporter.export(self.exercise, filepath)

        self.assertTrue(os.path.exists(result))
        self.assertGreater(os.path.getsize(result), 0)
        os.remove(filepath)


if __name__ == '__main__':
    unittest.main(verbosity=2)
