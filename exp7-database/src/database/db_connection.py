# -*- coding: utf-8 -*-
"""
实验7：应用数据库 - 数据库连接管理（单例模式）

设计要点：
    1. 单例模式：全局只有一个数据库连接实例，避免重复创建
    2. 上下文管理器：支持 with 语句，自动管理连接生命周期
    3. 异常处理：捕获 sqlite3 异常并统一处理
    4. 外键约束：连接时自动开启 PRAGMA foreign_keys = ON
"""

import sqlite3
import os
import threading


class DatabaseConnection:
    """数据库连接管理类（单例模式）

    使用方式：
        # 方式1：上下文管理器
        with DatabaseConnection() as conn:
            cursor = conn.execute("SELECT * FROM students")
            rows = cursor.fetchall()

        # 方式2：直接获取连接
        db = DatabaseConnection()
        conn = db.get_connection()
    """

    _instance = None
    _lock = threading.Lock()
    _db_lock = threading.Lock()  # 数据库操作锁，保护并发读写

    def __new__(cls, *args, **kwargs):
        """单例模式：确保全局只有一个实例"""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
        return cls._instance

    def __init__(self, db_path: str = None):
        """初始化数据库连接

        Args:
            db_path: 数据库文件路径，默认为实例目录下的 quiz.db
        """
        if self._initialized:
            return
        if db_path is None:
            # 默认数据库文件放在项目根目录
            base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            db_path = os.path.join(base_dir, 'quiz.db')
        self._db_path = db_path
        self._connection = None
        self._initialized = True

    def get_connection(self) -> sqlite3.Connection:
        """获取数据库连接（惰性创建）"""
        if self._connection is None:
            try:
                self._connection = sqlite3.connect(
                    self._db_path,
                    check_same_thread=False
                )
                # 开启外键约束
                self._connection.execute("PRAGMA foreign_keys = ON")
                # Row工厂：让查询结果可以通过列名访问
                self._connection.row_factory = sqlite3.Row
            except sqlite3.Error as e:
                raise RuntimeError(f"数据库连接失败: {e}")
        return self._connection

    def execute(self, sql: str, params: tuple = None):
        """执行SQL语句（非查询）

        Args:
            sql: SQL语句（参数化查询用?占位）
            params: 参数元组
        """
        conn = self.get_connection()
        try:
            with self._db_lock:
                if params:
                    cursor = conn.execute(sql, params)
                else:
                    cursor = conn.execute(sql)
                conn.commit()
            return cursor
        except sqlite3.Error as e:
            conn.rollback()
            raise RuntimeError(f"SQL执行失败: {e}\nSQL: {sql}")

    def query(self, sql: str, params: tuple = None) -> list:
        """执行查询SQL，返回结果列表

        Args:
            sql: 查询SQL
            params: 参数元组
        Returns:
            结果列表，每行是 sqlite3.Row 对象（支持列名访问）
        """
        conn = self.get_connection()
        try:
            with self._db_lock:
                if params:
                    cursor = conn.execute(sql, params)
                else:
                    cursor = conn.execute(sql)
                return cursor.fetchall()
        except sqlite3.Error as e:
            raise RuntimeError(f"查询失败: {e}\nSQL: {sql}")

    def query_one(self, sql: str, params: tuple = None):
        """查询单条记录"""
        conn = self.get_connection()
        try:
            with self._db_lock:
                if params:
                    cursor = conn.execute(sql, params)
                else:
                    cursor = conn.execute(sql)
                return cursor.fetchone()
        except sqlite3.Error as e:
            raise RuntimeError(f"查询失败: {e}\nSQL: {sql}")

    def close(self):
        """关闭数据库连接"""
        if self._connection:
            try:
                self._connection.close()
            except sqlite3.Error:
                pass
            finally:
                self._connection = None

    # ============================
    # 上下文管理器支持
    # ============================
    def __enter__(self) -> sqlite3.Connection:
        """进入上下文：返回连接对象"""
        return self.get_connection()

    def __exit__(self, exc_type, exc_val, exc_tb):
        """退出上下文：如有异常则回滚，不自动关闭（单例复用）"""
        if exc_type is not None and self._connection:
            self._connection.rollback()
        return False  # 不抑制异常

    @classmethod
    def reset_instance(cls):
        """重置单例（用于测试）"""
        if cls._instance:
            cls._instance.close()
        cls._instance = None
        cls._lock = threading.Lock()
