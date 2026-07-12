# -*- coding: utf-8 -*-
"""实验8：基于复用的软件构造 - 适配器模式包初始化"""

from .exercise_adapter import ExerciseAdapter
from .web_exercise_adapter import WebExerciseAdapter
from .mobile_exercise_adapter import MobileExerciseAdapter

__all__ = ['ExerciseAdapter', 'WebExerciseAdapter', 'MobileExerciseAdapter']
