# -*- coding: utf-8 -*-
"""
实验7：应用数据库 - 练习结果DAO（数据访问对象）

提供对 results 表的CRUD操作，记录每次练习的总分。
"""

from .db_connection import DatabaseConnection


class ResultDAO:
    """练习结果数据访问对象"""

    def __init__(self):
        self._db = DatabaseConnection()

    def insert(self, student_id: int, exercise_id: int, score: float, total: int) -> int:
        """新增练习结果

        Args:
            student_id: 学生ID
            exercise_id: 练习卷ID（可为None）
            score: 得分（0-100）
            total: 总题数
        Returns:
            结果ID
        """
        cursor = self._db.execute(
            "INSERT INTO results (student_id, exercise_id, score, total) "
            "VALUES (?, ?, ?, ?)",
            (student_id, exercise_id, score, total)
        )
        return cursor.lastrowid

    def find_by_student(self, student_id: int) -> list:
        """查询某学生的所有练习结果"""
        rows = self._db.query(
            "SELECT * FROM results WHERE student_id = ? ORDER BY completed_at DESC",
            (student_id,)
        )
        return [dict(r) for r in rows]

    def find_recent(self, limit: int = 20) -> list:
        """查询最近的练习结果"""
        rows = self._db.query(
            "SELECT r.*, s.name AS student_name, s.class_name "
            "FROM results r JOIN students s ON r.student_id = s.id "
            "ORDER BY r.completed_at DESC LIMIT ?",
            (limit,)
        )
        return [dict(r) for r in rows]

    def find_ranking(self, limit: int = 20) -> list:
        """查询成绩排名（按平均分降序）"""
        rows = self._db.query(
            "SELECT s.id, s.name, s.class_name, "
            "COUNT(r.id) AS exercise_count, "
            "ROUND(AVG(r.score), 1) AS avg_score, "
            "MAX(r.score) AS best_score, "
            "MIN(r.score) AS worst_score "
            "FROM students s LEFT JOIN results r ON r.student_id = s.id "
            "GROUP BY s.id ORDER BY avg_score DESC LIMIT ?",
            (limit,)
        )
        return [dict(r) for r in rows]

    def find_trend_by_student(self, student_id: int) -> list:
        """查询某学生的成绩趋势（按时间升序）"""
        rows = self._db.query(
            "SELECT id, score, total, completed_at "
            "FROM results WHERE student_id = ? ORDER BY completed_at ASC",
            (student_id,)
        )
        return [dict(r) for r in rows]

    def find_class_stats(self) -> list:
        """查询班级平均分统计"""
        rows = self._db.query(
            "SELECT s.class_name, "
            "COUNT(DISTINCT s.id) AS student_count, "
            "ROUND(AVG(r.score), 1) AS avg_score, "
            "SUM(r.total) AS total_questions "
            "FROM students s LEFT JOIN results r ON r.student_id = s.id "
            "WHERE s.class_name != '' "
            "GROUP BY s.class_name ORDER BY avg_score DESC"
        )
        return [dict(r) for r in rows]

    def count(self) -> int:
        """统计结果总数"""
        row = self._db.query_one("SELECT COUNT(*) AS cnt FROM results")
        return row['cnt'] if row else 0

    def delete_by_id(self, result_id: int):
        """按ID删除结果"""
        self._db.execute("DELETE FROM results WHERE id = ?", (result_id,))
