# -*- coding: utf-8 -*-
"""
实验7：应用数据库 - 统计分析服务

功能：
    1. 统计错误率高的题目（发现普遍存在的问题）
    2. 学生成绩趋势分析
    3. 班级平均分统计
    4. 运算类型正确率对比
"""

from ..database.db_connection import DatabaseConnection


class StatisticsService:
    """统计分析服务

    通过SQL聚合查询分析学生答题数据，发现教学中的薄弱环节。
    """

    def __init__(self):
        self._db = DatabaseConnection()

    def get_high_error_questions(self, limit: int = 10) -> list:
        """统计错误率最高的题目（发现普遍存在的问题）

        SQL逻辑：
            JOIN answers + questions，按题目分组，
            计算错误率 = 错误数 / 总答题数

        Returns:
            [{'id', 'operand1', 'operator', 'operand2', 'answer',
              'total_answers', 'wrong_count', 'error_rate'}, ...]
        """
        rows = self._db.query(
            "SELECT q.id, q.operand1, q.operand2, q.operator, q.answer, "
            "COUNT(a.id) AS total_answers, "
            "SUM(CASE WHEN a.is_correct = 0 THEN 1 ELSE 0 END) AS wrong_count, "
            "ROUND(100.0 * SUM(CASE WHEN a.is_correct = 0 THEN 1 ELSE 0 END) / COUNT(a.id), 1) AS error_rate "
            "FROM questions q JOIN answers a ON a.question_id = q.id "
            "GROUP BY q.id "
            "ORDER BY error_rate DESC, wrong_count DESC LIMIT ?",
            (limit,)
        )
        return [dict(r) for r in rows]

    def get_student_ranking(self, limit: int = 20) -> list:
        """获取学生成绩排名

        Returns:
            [{'id', 'name', 'class_name', 'exercise_count', 'avg_score',
              'best_score', 'worst_score'}, ...]
        """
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

    def get_student_trend(self, student_id: int) -> list:
        """获取学生成绩趋势

        Returns:
            [{'id', 'score', 'total', 'completed_at'}, ...] 按时间升序
        """
        rows = self._db.query(
            "SELECT id, score, total, completed_at "
            "FROM results WHERE student_id = ? ORDER BY completed_at ASC",
            (student_id,)
        )
        return [dict(r) for r in rows]

    def get_class_stats(self) -> list:
        """获取班级平均分统计

        Returns:
            [{'class_name', 'student_count', 'avg_score', 'total_questions'}, ...]
        """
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

    def get_operator_accuracy(self) -> list:
        """获取运算类型正确率对比（加法 vs 减法）

        Returns:
            [{'operator', 'total_answers', 'correct_count', 'wrong_count', 'accuracy'}, ...]
        """
        rows = self._db.query(
            "SELECT q.operator, "
            "COUNT(a.id) AS total_answers, "
            "SUM(CASE WHEN a.is_correct = 1 THEN 1 ELSE 0 END) AS correct_count, "
            "SUM(CASE WHEN a.is_correct = 0 THEN 1 ELSE 0 END) AS wrong_count, "
            "ROUND(100.0 * SUM(CASE WHEN a.is_correct = 1 THEN 1 ELSE 0 END) / COUNT(a.id), 1) AS accuracy "
            "FROM answers a JOIN questions q ON a.question_id = q.id "
            "GROUP BY q.operator"
        )
        return [dict(r) for r in rows]

    def get_difficulty_stats(self) -> list:
        """获取按难度分类的正确率统计

        Returns:
            [{'difficulty', 'total', 'correct', 'accuracy'}, ...]
        """
        rows = self._db.query(
            "SELECT q.difficulty, "
            "COUNT(a.id) AS total, "
            "SUM(CASE WHEN a.is_correct = 1 THEN 1 ELSE 0 END) AS correct, "
            "ROUND(100.0 * SUM(CASE WHEN a.is_correct = 1 THEN 1 ELSE 0 END) / COUNT(a.id), 1) AS accuracy "
            "FROM answers a JOIN questions q ON a.question_id = q.id "
            "GROUP BY q.difficulty ORDER BY q.difficulty"
        )
        return [dict(r) for r in rows]

    def get_overview(self) -> dict:
        """获取系统概览统计"""
        student_count = self._db.query_one("SELECT COUNT(*) AS cnt FROM students")
        question_count = self._db.query_one("SELECT COUNT(*) AS cnt FROM questions")
        answer_count = self._db.query_one("SELECT COUNT(*) AS cnt FROM answers")
        result_count = self._db.query_one("SELECT COUNT(*) AS cnt FROM results")
        avg_score = self._db.query_one("SELECT ROUND(AVG(score), 1) AS avg FROM results")

        return {
            'student_count': student_count['cnt'] if student_count else 0,
            'question_count': question_count['cnt'] if question_count else 0,
            'answer_count': answer_count['cnt'] if answer_count else 0,
            'result_count': result_count['cnt'] if result_count else 0,
            'avg_score': avg_score['avg'] if avg_score and avg_score['avg'] else 0.0,
        }
