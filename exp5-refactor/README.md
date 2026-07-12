# 实验5：软件重构与交付 - 加减法口算练习

## 一、实验概述

在实验4（OOP + Web交互菜单）的基础上，对程序进行软件重构，应用多种重构方法改善代码质量，并使用TDD测试驱动开发，最终打包为可执行程序。

## 二、重构前与重构后类图比较

### 重构前的类结构（实验4）

```
┌─────────────────────────────────────────────────┐
│                   app.py                         │
│  直接实例化具体类：                                │
│    exercise_service = ExerciseService()          │
│    grading_service = GradingService()            │
│    practice_service = InteractivePracticeService()│
└──────────────┬──────────────────────────────────┘
               │ 直接依赖
               ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐
│ExerciseService│  │GradingService│  │InteractivePractice   │
│              │  │              │  │Service                │
│ - 用if-elif  │  │ - 答案转换   │  │ - 会话管理            │
│   判断type   │  │   逻辑内联   │  │                       │
│ - 散落参数   │  │ - 硬编码路径 │  │                       │
│   count,type │  │              │  │                       │
│ - 硬编码100  │  │              │  │                       │
└──────────────┘  └──────────────┘  └──────────────────────┘
       │
       ▼
┌──────────────┐
│Question      │
│ - calculate()│  ← 用if-else判断运算符
│   if '+'     │
│   elif '-'   │
└──────────────┘
```

**重构前的问题：**
1. app.py直接依赖具体类，不符合依赖倒置原则
2. ExerciseService中用if-elif-else判断exercise_type字符串
3. Question.calculate()中用if-else判断operator
4. 生成方法参数散落（count, exercise_type, ...）
5. 硬编码常量（100、端口号等）散落各处
6. 大方法包含多段逻辑，难以测试和复用
7. 没有接口抽象，无法替换实现

### 重构后的类结构（实验5）

```
┌─────────────────────────────────────────────────────┐
│                     app.py                           │
│  通过ServiceFactory创建服务（依赖注入）：              │
│    exercise_service = ServiceFactory                 │
│                        .create_exercise_service()    │
│    grading_service = ServiceFactory                  │
│                      .create_grading_service()       │
│    practice_service = ServiceFactory                 │
│                       .create_practice_service()     │
└──────────┬──────────────────────────┬───────────────┘
           │ 依赖抽象接口              │
           ▼                          ▼
┌──────────────────┐        ┌──────────────────┐
│IExerciseService  │        │IGradingService   │
│  (ABC接口)       │        │  (ABC接口)       │
│ + generate()     │        │ + grade()        │
│ + get_types()    │        │ + save_csv()     │
└────────┬─────────┘        └────────┬─────────┘
         │ 实现                       │ 实现
         ▼                            ▼
┌──────────────────┐        ┌──────────────────┐
│ExerciseService   │        │GradingService    │
│ - 接收GenerateReq│        │ - _create_answers│ ← 提取方法
│ - 通过枚举获取策略│        │ - _create_single │ ← 提取方法
│ - _generate_uniq │←提取方法│                  │
└────────┬─────────┘        └──────────────────┘
         │ 使用
         ▼
┌──────────────────┐  ┌──────────────────────┐
│GenerateRequest   │  │  OperationType(Enum) │
│ (参数对象dataclass)│  │  ADDITION            │
│ - count          │  │  SUBTRACTION         │
│ - op_type        │  │  MIXED               │
│ - min_value      │  │ + strategies (属性)  │ ← 多态替代条件
│ - max_value      │  │ + from_string()      │
└──────────────────┘  └──────────┬───────────┘
                                 │ 关联
                    ┌────────────┼────────────┐
                    ▼            ▼            ▼
              ┌──────────┐ ┌──────────┐ ┌──────────┐
              │Addition  │ │Subtract  │ │  Question│
              │Strategy  │ │Strategy  │ │ - 通过枚 │
              │+generate │ │+generate │ │  举获取  │
              │+calculate│ │+calculate│ │  策略计算│
              └──────────┘ └──────────┘ └──────────┘

┌──────────────────┐
│ ServiceFactory    │ ← 工厂模式
│ + create_exercise │
│ + create_grading  │
│ + create_practice │
│ + create_all()    │
│ + reset()         │
└──────────────────┘

┌──────────────────┐
│ AppConfig         │ ← 引入配置
│ - PORT = 5005    │
│ - DEFAULT_COUNT  │
│ - OPERAND_MAX    │
│ - OUTPUT_DIR     │
└──────────────────┘
```

**重构后的改进：**
1. app.py通过工厂创建服务，依赖抽象接口（依赖倒置）
2. 用OperationType枚举+策略替代if-else条件判断
3. GenerateRequest参数对象封装散落参数
4. AppConfig集中管理所有配置常量
5. 大方法拆分为小方法，职责单一
6. ABC接口定义服务契约，可替换实现

## 三、使用的重构方法

### 1. 提取接口（Extract Interface）
- **IExerciseService** (`src/service/i_exercise_service.py`)：定义练习题服务接口
- **IGradingService** (`src/service/i_grading_service.py`)：定义判题服务接口
- 使用Python ABC（Abstract Base Class）实现

### 2. 引入工厂模式（Factory Pattern）
- **ServiceFactory** (`src/factory/service_factory.py`)
- `create_exercise_service()`, `create_grading_service()`, `create_practice_service()`
- 集中创建服务对象，实现依赖注入
- 支持单例缓存和重置（便于测试）

### 3. 提取参数对象（Introduce Parameter Object）
- **GenerateRequest** (`src/model/generate_request.py`)
- 使用Python `@dataclass` 封装生成参数
- 包含：count, op_type, min_value, max_value
- 替代了散落的多个参数传递

### 4. 以多态替代条件（Replace Conditional with Polymorphism）
- **OperationType** (`src/strategy/operation_type.py`)：Enum枚举
  - `ADDITION`, `SUBTRACTION`, `MIXED`
  - 每个枚举值通过`strategies`属性关联策略列表
- 重构前：`if type == 'add': ... elif type == 'sub': ... else: ...`
- 重构后：`strategies = request.op_type.strategies`，直接获取策略列表

### 5. 提取方法（Extract Method）
- **Answer._normalize_answer()**：从构造函数中提取答案类型转换逻辑
- **ExerciseResult._calculate_score()**：提取得分计算逻辑
- **ExerciseResult.get_grade()**：用查表替代多分支if-else
- **ExerciseService._generate_unique_questions()**：提取题目去重生成逻辑
- **GradingService._create_answers() / _create_single_answer()**：提取批改逻辑
- **PracticeSession._update_score() / _advance()**：提取状态更新逻辑

### 6. 引入配置（Introduce Configuration）
- **AppConfig** (`src/config/app_config.py`)
- 集中管理：端口号、默认题数、数值范围、输出目录等
- 替代了散落在代码中的硬编码值

## 四、TDD测试驱动开发

### 测试文件
- `tests/test_exercise_service.py`：练习题服务测试（7个测试用例）
- `tests/test_grading_service.py`：判题服务测试（8个测试用例）
- `tests/test_service_factory.py`：服务工厂测试（6个测试用例）
- `tests/run_tests.py`：测试运行器

### TDD流程
1. **先写测试**：定义期望行为和边界条件
2. **运行测试**：验证测试失败（功能未实现）
3. **写实现**：编写最小代码使测试通过
4. **重构**：优化代码结构，保持测试通过

### 测试覆盖
- 练习题生成（加法/减法/混合/边界值/去重）
- 判题批改（全对/全错/部分对/异常输入/容错）
- 工厂模式（创建/单例/重置/类型检查）

## 五、程序打包

### 打包配置
- `pyproject.toml`：现代打包配置（PEP 517/518）
- `setup.py`：传统打包脚本（兼容）

### 安装方式
```bash
# 开发模式安装（可编辑）
pip install -e .

# 正式安装
pip install .

# 安装后可通过命令行运行
math-quiz
```

### 运行方式
```bash
# 直接运行
python app.py

# 使用批处理
run.bat
```

## 六、文件结构

```
exp5-refactor/
├── app.py                          # 程序入口（使用ServiceFactory）
├── src/
│   ├── model/                      # 模型层
│   │   ├── question.py             # 题目类（多态计算）
│   │   ├── exercise.py             # 练习题集合
│   │   ├── answer.py               # 答案类（提取方法）
│   │   ├── exercise_result.py      # 结果类（提取方法）
│   │   └── generate_request.py     # 参数对象（重构新增）
│   ├── strategy/                   # 策略层
│   │   ├── operation_strategy.py   # 策略接口
│   │   ├── addition_strategy.py    # 加法策略
│   │   ├── subtraction_strategy.py # 减法策略
│   │   └── operation_type.py       # 运算类型枚举（重构新增）
│   ├── service/                    # 服务层
│   │   ├── i_exercise_service.py   # 接口（重构新增）
│   │   ├── i_grading_service.py    # 接口（重构新增）
│   │   ├── exercise_service.py     # 实现
│   │   ├── grading_service.py      # 实现
│   │   └── interactive_practice_service.py
│   ├── factory/                    # 工厂层（重构新增）
│   │   └── service_factory.py      # 服务工厂
│   ├── data/                       # 数据层
│   │   ├── csv_reader.py
│   │   ├── csv_writer.py
│   │   └── data_validator.py
│   ├── config/                     # 配置层（重构新增）
│   │   └── app_config.py
│   └── controller/                 # 控制器
│       └── menu_controller.py
├── templates/                      # HTML模板
├── static/                         # 静态资源
├── tests/                          # TDD测试
├── pyproject.toml                  # 打包配置
├── setup.py                        # 打包脚本
├── README.md
├── run.bat
└── .gitignore
```

## 七、检查要点对照

| 检查要点 | 实现位置 |
|---------|---------|
| 在OOP基础上进行重构 | 全部代码基于实验4的OOP架构重构 |
| 重构前后类图比较 | 见上方第二节 |
| 重构方法-提取方法 | Answer._normalize_answer, ExerciseService._generate_unique_questions等 |
| 重构方法-提取类 | ServiceFactory, AppConfig, GenerateRequest |
| 重构方法-引入参数对象 | GenerateRequest (dataclass) |
| 重构方法-以多态替代条件 | OperationType枚举 + 策略模式 |
| 提取接口 | IExerciseService, IGradingService (ABC) |
| 引入工厂模式 | ServiceFactory |
| 引入配置 | AppConfig |
| 打包成可执行程序 | pyproject.toml + setup.py, pip install -e . |
| TDD测试驱动开发 | tests/ 目录，run_tests.py，app.py启动前先运行测试 |
| Git代码管理 | .gitignore |

## 八、运行说明

```bash
# 1. 安装依赖
pip install flask

# 2. 运行测试（TDD）
python tests/run_tests.py

# 3. 启动应用
python app.py

# 4. 访问
http://127.0.0.1:5005
```
