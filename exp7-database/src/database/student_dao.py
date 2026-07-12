# -*- coding: utf-8 -*-
"""
实验7：应用数据库 - 学生DAO（数据访问对象）

提供对 students 表的CRUD操作，支持每位同学的注册和使用记录。
"""

from .db_connection import DatabaseConnection


class StudentDAO:
    """学生数据访问对象"""

    def __init__(self):
        self._db = DatabaseConnection()

    def insert(self, name: str, class_name: str = '') -> int:
        """新增学生

        Args:
            name: 学生姓名
            class_name: 班级
        Returns:
            学生ID
        """
        cursor = self._db.execute(
            "INSERT INTO students (name, class_name) VALUES (?, ?)",
            (name, class_name)
        )
        return cursor.lastrowid

    def find_by_id(self, student_id: int) -> dict:
        """按ID查询学生"""
        row = self._db.query_one(
            "SELECT * FROM students WHERE id = ?",
            (student_id,)
        )
        return dict(row) if row else None

    def find_by_name(self, name: str) -> list:
        """按姓名查询学生"""
        rows = self._db.query(
            "SELECT * FROM students WHERE name LIKE ? ORDER BY created_at DESC",
            (f"%{name}%",)
        )
        return [dict(r) for r in rows]

    def find_all(self) -> list:
        """查询所有学生"""
        rows = self._db.query(
            "SELECT * FROM students ORDER BY created_at DESC"
        )
        return [dict(r) for r in rows]

    def update(self, student_id: int, name: str = None, class_name: str = None):
        """更新学生信息"""
        student = self.find_by_id(student_id)
        if not student:
            raise ValueError(f"学生不存在: id={student_id}")
        new_name = name if name is not None else student['name']
        new_class = class_name if class_name is not None else student['class_name']
        self._db.execute(
            "UPDATE students SET name = ?, class_name = ? WHERE id = ?",
            (new_name, new_class, student_id)
        )

    def delete_by_id(self, student_id: int):
        """按ID删除学生（级联删除答题记录和结果）"""
        self._db.execute("DELETE FROM students WHERE id = ?", (student_id,))

    def count(self) -> int:
        """统计学生总数"""
        row = self._db.query_one("SELECT COUNT(*) AS cnt FROM students")
        return row['cnt'] if row else 0

    def get_student_stats(self, student_id: int) -> dict:
        """获取学生使用记录统计

        Returns:
            {'name': 姓名, 'class': 班级, 'total_answers': 总答题数,
             'correct': 正确数, 'wrong': 错误数, 'exercises': 练习次数, 'avg_score': 平均分}
        """
        student = self.find_by_id(student_id)
        if not student:
            return None

        # 答题统计
        ans_row = self._db.query_one(
            "SELECT COUNT(*) AS total, "
            "SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) AS correct, "
            "SUM(CASE WHEN is_correct = 0 THEN 1 ELSE 0 END) AS wrong "
            "FROM answers WHERE student_id = ?",
            (student_id,)
        )
        # 练习结果统计
        res_row = self._db.query_one(
            "SELECT COUNT(*) AS cnt, AVG(score) AS avg_score FROM results WHERE student_id = ?",
            (student_id,)
        )

        return {
            'id': student_id,
            'name': student['name'],
            'class_name': student['class_name'],
            'total_answers': ans_row['total'] if ans_row else 0,
            'correct': ans_row['correct'] if ans_row else 0,
            'wrong': ans_row['wrong'] if ans_row else 0,
            'exercises': res_row['cnt'] if res_row else 0,
            'avg_score': round(res_row['avg_score'], 1) if res_row and res_row['avg_score'] else 0.0,
        }
