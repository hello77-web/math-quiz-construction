# 实验3：数据处理的软件构造

## 实验概述

在实验2的面向对象架构基础上，扩展数据处理功能：
- CSV文件格式存储练习数据
- 自动判题、打分、保存成绩
- 支持选择加法练习、减法练习、加减混合练习
- 完整的Web界面操作流程

## 检查要点

### 1. 交互流程图

```
启动程序 → 打开Web页面(5003端口)
                    │
        ┌───────────┼───────────┐
        ▼           ▼           ▼
    [生成练习]  [上传判题]  [在线答题]
        │           │           │
        ├─选择类型    ├─选择CSV    ├─去"生成练习"
        ├─选择数量    ├─上传文件    │  先生成题目
        ├─点击生成    ├─自动判题    │  再填入答案
        ├─查看题目    ├─显示得分    ├─提交判题
        └─下载CSV     └─保存结果    └─显示结果
```

### 2. CSV文件格式存储数据

使用Python标准库 `csv` 模块进行数据读写：

**练习题格式（5列）：**
```
题号,操作数1,运算符,操作数2,正确答案
1,3,+,5,8
2,10,-,6,4
```

**答案格式（7列）：**
```
题号,操作数1,运算符,操作数2,正确答案,用户答案,是否正确
1,3,+,5,8,8,对
2,10,-,6,4,3,错
```

**结果格式：** 包含统计摘要和详细答题记录。

### 3. 防御性编程

在以下模块中全面实施了防御性编程：

- `csv_reader.py`：
  - 检查文件是否存在 (`os.path.exists`)
  - 验证文件扩展名
  - 跳过空行和注释行（`#`开头）
  - 跳过表头行
  - 验证每列数据格式和范围
  - 捕获并报告解析错误，不中断整体处理
  - 捕获 `PermissionError`、`UnicodeDecodeError`

- `data_validator.py`：
  - 操作数范围检查 [0, 100]
  - 运算符有效性检查（正则 `^[+\-]$`）
  - 题目数量范围检查 [1, 200]
  - 答案格式验证（必须是整数）
  - 文件名安全检查（防止路径遍历攻击）

- `app.py`：
  - Flask上传文件大小限制 (16MB)
  - 文件名安全处理 (`secure_filename`)
  - 参数验证和错误处理
  - HTTP错误码处理 (400, 404, 413, 500)

### 4. 字符串和正则表达式

`re` 模块在多个模块中使用：

```python
# data_validator.py - 验证运算符
OPERATOR_PATTERN = re.compile(r'^[+\-]$')
INTEGER_PATTERN = re.compile(r'^[\-]?\d+$')
CSV_ROW_PATTERN = re.compile(r'^\d+\s*,\s*\d+\s*,\s*[+\-*/]\s*,\s*\d+')

# csv_reader.py - 解析CSV行格式
LINE_PATTERN_EXERCISE = re.compile(
    r'^\s*(\d+)\s*,\s*(\d+)\s*,\s*([+\-*/])\s*,\s*(\d+)\s*,\s*(-?\d+)\s*$'
)
```

### 5. 数据建模和数据结构

| 类名 | 职责 | 关键属性 |
|------|------|----------|
| `Question` | 封装口算题 | operand1, operand2, operator, answer |
| `Exercise` | 题目集合+迭代器 | questions列表, 统计方法 |
| `Answer` | 用户答题记录 | question, user_answer, is_correct |
| `ExerciseResult` | 练习评分结果 | answers列表, score, accuracy, grade |

### 6. 表驱动编程

在 `exercise_service.py` 中使用 `dict` 映射运算符到策略实例，避免 if-else 链：

```python
# 操作类型映射表
OPERATION_TABLE = {
    'add': ['addition'],
    'sub': ['subtraction'],
    'mix': ['addition', 'subtraction'],
}

# 策略实例映射表
_strategy_map = {
    '+': addition_strategy,
    '-': subtraction_strategy,
}

# 类型名称映射表
TYPE_NAME_TABLE = {
    'add': '加法练习',
    'sub': '减法练习',
    'mix': '加减混合练习',
}
```

### 7. 契约式编程

关键方法使用 `assert` 实现前置/后置条件检查：

**前置条件示例（Question.__init__）：**
```python
assert isinstance(operand1, int) and operand1 >= 0
assert isinstance(operand2, int) and operand2 >= 0
assert operator in ('+', '-')
```

**后置条件示例（ExerciseResult.__init__）：**
```python
assert 0 <= self._score <= 100
assert self._total == len(self.answers)
assert self._correct_count + self._wrong_count == self._total
```

**方法级契约示例（ExerciseService.generate_exercise）：**
```python
# 前置条件
assert 1 <= count <= 200
assert exercise_type in self.OPERATION_TABLE
# 后置条件
assert exercise.count == count
```

### 8. 设计文档

**类图（文字描述）：**

```
┌─────────────────┐     ┌─────────────────┐
│    Question     │     │    Exercise     │
├─────────────────┤     ├─────────────────┤
│ +operand1: int  │     │ -_questions: [] │
│ +operand2: int  │     │ -_index: int    │
│ +operator: str  │◄────│ +add(question)  │
│ +answer: int    │     │ +count: int     │
│ +calculate()    │     │ +__iter__()     │
│ +to_dict()      │     │ +__next__()     │
└─────────────────┘     └─────────────────┘
        ▲                       │
        │                       │ contains
        │                       ▼
┌─────────────────┐     ┌─────────────────┐
│    Answer       │     │ExerciseResult   │
├─────────────────┤     ├─────────────────┤
│ +question       │     │ +answers: []    │
│ +user_answer    │     │ +score: float   │
│ +is_correct     │     │ +accuracy: float│
│ +correct_answer │     │ +get_grade()    │
└─────────────────┘     └─────────────────┘

┌──────────────────────┐
│  OperationStrategy   │ (抽象)
├──────────────────────┤
│ +generate(): Question│
│ +get_operator(): str │
└──────────────────────┘
          △
    ┌─────┴─────┐
    ▼           ▼
┌────────┐ ┌───────────┐
│Addition│ │Subtraction│
│Strategy│ │Strategy   │
└────────┘ └───────────┘
```

### 9. 测试数据和单元测试

测试文件在 `tests/` 目录下：

- `test_csv.py`：测试 CSV 读写、数据验证、练习服务、判题服务
- `test_grading.py`：测试 Answer 模型、ExerciseResult 模型、Question 契约、判题边界情况

**示例数据文件：** `data/sample_exercise.csv` 包含15道样例题。

运行测试：
```bash
cd exp3-data
python -m pytest tests/ -v
# 或
python -m unittest discover tests/
```

### 10. Git代码管理

- `.gitignore` 配置排除 `__pycache__/`、`*.pyc`、`venv/`、结果文件等
- 代码提交使用 UTF-8 编码，中文注释

## 项目结构

```
exp3-data/
├── app.py                         # Flask入口（端口5003）
├── src/
│   ├── model/                     # 数据模型
│   │   ├── question.py            # 题目类（契约检查）
│   │   ├── exercise.py            # 练习题集合（迭代器模式）
│   │   ├── answer.py              # 答案类
│   │   └── exercise_result.py     # 练习结果类（打分统计）
│   ├── strategy/                  # 策略模式
│   │   ├── operation_strategy.py  # 抽象策略基类
│   │   ├── addition_strategy.py   # 加法策略
│   │   └── subtraction_strategy.py# 减法策略
│   ├── generator/                 # 生成器
│   │   └── exercise_generator.py  # 练习题生成器
│   ├── data/                      # 数据处理
│   │   ├── csv_reader.py          # CSV读取（防御性+正则）
│   │   ├── csv_writer.py          # CSV写入
│   │   └── data_validator.py      # 数据验证（正则+防御性）
│   └── service/                   # 业务逻辑
│       ├── exercise_service.py    # 练习题服务（表驱动）
│       └── grading_service.py     # 判题打分服务
├── templates/index.html           # Web界面
├── static/
│   ├── css/style.css              # 样式表
│   └── js/main.js                 # 前端交互脚本
├── tests/                         # 单元测试
│   ├── test_csv.py
│   └── test_grading.py
├── data/
│   └── sample_exercise.csv        # 示例数据
├── run.bat                        # 启动脚本
├── .gitignore
└── README.md
```

## 运行方式

### 方式一：使用 run.bat
双击 `run.bat`，自动启动服务器并打开浏览器。

### 方式二：命令行
```bash
cd exp3-data
python app.py
```

浏览器访问：http://127.0.0.1:5003

## 软件构造概念应用

| 概念 | 应用位置 | 说明 |
|------|----------|------|
| 策略模式 | strategy/ | 加法/减法算法封装为独立策略 |
| 迭代器模式 | exercise.py | Exercise实现`__iter__`/`__next__` |
| 表驱动编程 | exercise_service.py | dict映射类型到策略 |
| 契约式编程 | question.py, exercise_result.py等 | assert前置/后置条件 |
| 防御性编程 | csv_reader.py, data_validator.py | 异常处理、输入验证 |
| 依赖注入 | app.py, exercise_generator.py | 构造函数注入策略 |
| 单一职责原则 | 各模块分工明确 | 每个类一个职责 |
| 前后端分离 | Flask API + fetch | RESTful接口设计 |
