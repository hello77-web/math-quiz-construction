# -*- coding: utf-8 -*-
"""
实验7：应用数据库 - 题目DAO（数据访问对象）

提供对 questions 表的CRUD操作，使用参数化查询(?)防止SQL注入。
"""

from .db_connection import DatabaseConnection


class QuestionDAO:
    """题目数据访问对象"""

    def __init__(self):
        self._db = DatabaseConnection()

    def insert(self, operand1: int, operand2: int, operator: str, answer: int, difficulty: str = 'medium') -> int:
        """新增题目

        Args:
            operand1: 操作数1
            operand2: 操作数2
            operator: 运算符 '+' 或 '-'
            answer: 正确答案
            difficulty: 难度 'easy'/'medium'/'hard'
        Returns:
            新插入的题目ID
        """
        cursor = self._db.execute(
            "INSERT INTO questions (operand1, operand2, operator, answer, difficulty) "
            "VALUES (?, ?, ?, ?, ?)",
            (operand1, operand2, operator, answer, difficulty)
        )
        return cursor.lastrowid

    def find_by_id(self, question_id: int) -> dict:
        """按ID查询题目"""
        row = self._db.query_one(
            "SELECT * FROM questions WHERE id = ?",
            (question_id,)
        )
        return dict(row) if row else None

    def find_all(self, limit: int = 100, offset: int = 0) -> list:
        """查询所有题目（分页）"""
        rows = self._db.query(
            "SELECT * FROM questions ORDER BY id LIMIT ? OFFSET ?",
            (limit, offset)
        )
        return [dict(r) for r in rows]

    def find_by_operator(self, operator: str) -> list:
        """按运算符查询题目"""
        rows = self._db.query(
            "SELECT * FROM questions WHERE operator = ? ORDER BY id",
            (operator,)
        )
        return [dict(r) for r in rows]

    def find_random(self, count: int = 10, operator: str = None) -> list:
        """随机抽取题目

        Args:
            count: 抽取数量
            operator: 运算符过滤（None表示混合）
        Returns:
            题目列表
        """
        if operator:
            rows = self._db.query(
                "SELECT * FROM questions WHERE operator = ? ORDER BY RANDOM() LIMIT ?",
                (operator, count)
            )
        else:
            rows = self._db.query(
                "SELECT * FROM questions ORDER BY RANDOM() LIMIT ?",
                (count,)
            )
        return [dict(r) for r in rows]

    def count(self) -> int:
        """统计题目总数"""
        row = self._db.query_one("SELECT COUNT(*) AS cnt FROM questions")
        return row['cnt'] if row else 0

    def update_difficulty(self, question_id: int, difficulty: str):
        """更新题目难度"""
        self._db.execute(
            "UPDATE questions SET difficulty = ? WHERE id = ?",
            (difficulty, question_id)
        )

    def delete_by_id(self, question_id: int):
        """按ID删除题目"""
        self._db.execute("DELETE FROM questions WHERE id = ?", (question_id,))

    def find_or_create(self, operand1: int, operand2: int, operator: str, answer: int) -> int:
        """查找或创建题目（避免重复）

        Returns:
            题目ID
        """
        row = self._db.query_one(
            "SELECT id FROM questions WHERE operand1 = ? AND operand2 = ? AND operator = ?",
            (operand1, operand2, operator)
        )
        if row:
            return row['id']
        return self.insert(operand1, operand2, operator, answer)
