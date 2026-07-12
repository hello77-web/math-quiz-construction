# -*- coding: utf-8 -*-
"""
实验5：软件重构与交付 - 服务工厂（重构：引入工厂模式）

重构前：app.py中直接new各个服务对象：
    exercise_service = ExerciseService()
    grading_service = GradingService()
    practice_service = InteractivePracticeService()

重构后：通过ServiceFactory统一创建，集中管理对象生命周期和依赖注入。
    factory = ServiceFactory()
    exercise_service = factory.create_exercise_service()
    grading_service = factory.create_grading_service()
    practice_service = factory.create_practice_service()

优势：
    - 调用方不依赖具体类，只依赖工厂和接口
    - 依赖关系集中管理，易于修改
    - 便于单元测试时替换Mock实现
"""

from ..service.i_exercise_service import IExerciseService
from ..service.i_grading_service import IGradingService
from ..service.exercise_service import ExerciseService
from ..service.grading_service import GradingService
from ..service.interactive_practice_service import InteractivePracticeService


class ServiceFactory:
    """服务工厂

    重构：引入工厂模式（Factory Pattern）
    集中创建所有服务对象，实现依赖注入。
    """

    _exercise_service: IExerciseService = None
    _grading_service: IGradingService = None
    _practice_service: InteractivePracticeService = None

    @classmethod
    def create_exercise_service(cls) -> IExerciseService:
        """创建练习题服务实例"""
        if cls._exercise_service is None:
            cls._exercise_service = ExerciseService()
        return cls._exercise_service

    @classmethod
    def create_grading_service(cls) -> IGradingService:
        """创建判题服务实例"""
        if cls._grading_service is None:
            cls._grading_service = GradingService()
        return cls._grading_service

    @classmethod
    def create_practice_service(cls) -> InteractivePracticeService:
        """创建交互练习服务实例"""
        if cls._practice_service is None:
            cls._practice_service = InteractivePracticeService()
        return cls._practice_service

    @classmethod
    def create_all(cls) -> dict:
        """一次性创建所有服务实例

        返回：
            dict: 包含所有服务实例的字典
        """
        return {
            'exercise_service': cls.create_exercise_service(),
            'grading_service': cls.create_grading_service(),
            'practice_service': cls.create_practice_service(),
        }

    @classmethod
    def reset(cls):
        """重置所有缓存的服务实例（用于测试）"""
        cls._exercise_service = None
        cls._grading_service = None
        cls._practice_service = None
