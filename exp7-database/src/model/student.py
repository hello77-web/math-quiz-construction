# -*- coding: utf-8 -*-
"""实验7：应用数据库 - 学生类"""


class Student:
    """学生类

    属性：
        id: 数据库ID
        name: 姓名
        class_name: 班级
        created_at: 注册时间
    """

    def __init__(self, name: str, class_name: str = '', student_id: int = None, created_at: str = None):
        assert name and isinstance(name, str), "name必须是非空字符串"
        self._id = student_id
        self._name = name
        self._class_name = class_name
        self._created_at = created_at

    @property
    def id(self):
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def class_name(self) -> str:
        return self._class_name

    @property
    def created_at(self):
        return self._created_at

    def to_dict(self) -> dict:
        return {
            'id': self._id,
            'name': self._name,
            'class_name': self._class_name,
            'created_at': self._created_at
        }

    @classmethod
    def from_db_row(cls, row: dict) -> 'Student':
        """从数据库行构建Student对象"""
        return cls(
            name=row['name'],
            class_name=row.get('class_name', ''),
            student_id=row['id'],
            created_at=row.get('created_at')
        )

    def __str__(self) -> str:
        return f"Student(id={self._id}, name='{self._name}', class='{self._class_name}')"

    def __repr__(self) -> str:
        return self.__str__()
