# -*- coding: utf-8 -*-
"""
实验7：应用数据库 - 数据库初始化器

功能：
    1. 执行 schema.sql 建表
    2. 插入示例测试数据（题目、学生）
    3. 提供初始化入口供 app.py 调用
"""

import os
from .db_connection import DatabaseConnection


class DatabaseInitializer:
    """数据库初始化器：建表 + 示例数据"""

    def __init__(self):
        self._db = DatabaseConnection()

    def initialize(self, insert_sample_data: bool = True):
        """初始化数据库：建表 + 可选插入示例数据

        Args:
            insert_sample_data: 是否插入示例数据
        """
        self._create_tables()
        if insert_sample_data:
            self._insert_sample_questions()
            self._insert_sample_students()
        print(f"[数据库] 初始化完成: {self._db._db_path}")

    def _create_tables(self):
        """执行 schema.sql 建表"""
        schema_path = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            'sql', 'schema.sql'
        )
        if not os.path.exists(schema_path):
            raise FileNotFoundError(f"建表SQL文件不存在: {schema_path}")

        with open(schema_path, 'r', encoding='utf-8') as f:
            schema_sql = f.read()

        conn = self._db.get_connection()
        try:
            conn.executescript(schema_sql)
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise RuntimeError(f"建表失败: {e}")

    def _insert_sample_questions(self):
        """插入示例题目数据（加法、减法各若干道）"""
        # 检查是否已有数据
        row = self._db.query_one("SELECT COUNT(*) AS cnt FROM questions")
        if row and row['cnt'] > 0:
            return  # 已有数据，不重复插入

        sample_questions = []
        # 加法题（简单）
        for a, b in [(1, 2), (3, 4), (5, 5), (10, 20), (15, 25), (7, 8), (12, 13), (6, 9)]:
            sample_questions.append((a, b, '+', a + b, 'easy'))
        # 加法题（中等）
        for a, b in [(25, 36), (47, 28), (55, 39), (34, 46), (18, 65)]:
            sample_questions.append((a, b, '+', a + b, 'medium'))
        # 减法题（简单）
        for a, b in [(5, 3), (10, 4), (8, 2), (9, 5), (7, 1), (6, 3), (10, 7), (8, 6)]:
            sample_questions.append((a, b, '-', a - b, 'easy'))
        # 减法题（中等）
        for a, b in [(50, 23), (78, 39), (65, 28), (92, 45), (81, 17)]:
            sample_questions.append((a, b, '-', a - b, 'medium'))

        conn = self._db.get_connection()
        try:
            conn.executemany(
                "INSERT INTO questions (operand1, operand2, operator, answer, difficulty) "
                "VALUES (?, ?, ?, ?, ?)",
                sample_questions
            )
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise RuntimeError(f"插入示例题目失败: {e}")

    def _insert_sample_students(self):
        """插入示例学生数据"""
        row = self._db.query_one("SELECT COUNT(*) AS cnt FROM students")
        if row and row['cnt'] > 0:
            return

        sample_students = [
            ('张三', '计算机一班'),
            ('李四', '计算机一班'),
            ('王五', '计算机二班'),
            ('赵六', '计算机二班'),
        ]

        conn = self._db.get_connection()
        try:
            conn.executemany(
                "INSERT INTO students (name, class_name) VALUES (?, ?)",
                sample_students
            )
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise RuntimeError(f"插入示例学生失败: {e}")

    def reset_database(self):
        """重置数据库（删除所有表数据，重新建表）"""
        conn = self._db.get_connection()
        try:
            # 按依赖顺序删除表
            for table in ['results', 'answers', 'exercise_questions', 'exercises', 'questions', 'students']:
                conn.execute(f"DROP TABLE IF EXISTS {table}")
            conn.commit()
            print("[数据库] 所有表已删除")
        except Exception as e:
            conn.rollback()
            raise RuntimeError(f"重置数据库失败: {e}")

        # 重新建表并插入数据
        self._create_tables()
        self._insert_sample_questions()
        self._insert_sample_students()
        print("[数据库] 已重置并重新初始化")
