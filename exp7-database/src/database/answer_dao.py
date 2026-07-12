# -*- coding: utf-8 -*-
"""
实验7：应用数据库 - 答案DAO（数据访问对象）

提供对 answers 表的CRUD操作，记录每位同学的答题情况。
"""

from .db_connection import DatabaseConnection


class AnswerDAO:
    """答案数据访问对象"""

    def __init__(self):
        self._db = DatabaseConnection()

    def insert(self, student_id: int, question_id: int, user_answer: int, is_correct: bool) -> int:
        """新增答题记录

        Args:
            student_id: 学生ID
            question_id: 题目ID
            user_answer: 学生作答
            is_correct: 是否正确
        Returns:
            记录ID
        """
        cursor = self._db.execute(
            "INSERT INTO answers (student_id, question_id, user_answer, is_correct) "
            "VALUES (?, ?, ?, ?)",
            (student_id, question_id, user_answer, 1 if is_correct else 0)
        )
        return cursor.lastrowid

    def batch_insert(self, records: list):
        """批量插入答题记录

        Args:
            records: [(student_id, question_id, user_answer, is_correct), ...]
        """
        conn = self._db.get_connection()
        data = [(r[0], r[1], r[2], 1 if r[3] else 0) for r in records]
        try:
            conn.executemany(
                "INSERT INTO answers (student_id, question_id, user_answer, is_correct) "
                "VALUES (?, ?, ?, ?)",
                data
            )
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise RuntimeError(f"批量插入答题记录失败: {e}")

    def find_by_student(self, student_id: int, limit: int = 100) -> list:
        """查询某学生的答题记录"""
        rows = self._db.query(
            "SELECT a.*, q.operand1, q.operand2, q.operator, q.answer AS correct_answer "
            "FROM answers a JOIN questions q ON a.question_id = q.id "
            "WHERE a.student_id = ? ORDER BY a.answered_at DESC LIMIT ?",
            (student_id, limit)
        )
        return [dict(r) for r in rows]

    def find_wrong_by_student(self, student_id: int, limit: int = 50) -> list:
        """查询某学生的错题记录"""
        rows = self._db.query(
            "SELECT a.*, q.operand1, q.operand2, q.operator, q.answer AS correct_answer "
            "FROM answers a JOIN questions q ON a.question_id = q.id "
            "WHERE a.student_id = ? AND a.is_correct = 0 ORDER BY a.answered_at DESC LIMIT ?",
            (student_id, limit)
        )
        return [dict(r) for r in rows]

    def find_by_question(self, question_id: int) -> list:
        """查询某题目的所有答题记录"""
        rows = self._db.query(
            "SELECT a.*, s.name AS student_name "
            "FROM answers a JOIN students s ON a.student_id = s.id "
            "WHERE a.question_id = ? ORDER BY a.answered_at DESC",
            (question_id,)
        )
        return [dict(r) for r in rows]

    def count_by_student(self, student_id: int) -> dict:
        """统计某学生的答题情况

        Returns:
            {'total': 总数, 'correct': 正确数, 'wrong': 错误数, 'accuracy': 正确率}
        """
        row = self._db.query_one(
            "SELECT COUNT(*) AS total, "
            "SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) AS correct, "
            "SUM(CASE WHEN is_correct = 0 THEN 1 ELSE 0 END) AS wrong "
            "FROM answers WHERE student_id = ?",
            (student_id,)
        )
        if not row or row['total'] == 0:
            return {'total': 0, 'correct': 0, 'wrong': 0, 'accuracy': 0.0}
        total = row['total']
        correct = row['correct'] or 0
        wrong = row['wrong'] or 0
        accuracy = round(100.0 * correct / total, 1)
        return {'total': total, 'correct': correct, 'wrong': wrong, 'accuracy': accuracy}

    def delete_by_student(self, student_id: int):
        """删除某学生的所有答题记录"""
        self._db.execute("DELETE FROM answers WHERE student_id = ?", (student_id,))
