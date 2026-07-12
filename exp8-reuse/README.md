# 实验8：基于复用的软件构造 - 加减法口算练习系统

## 一、项目概述

本实验基于OOP架构和数据库基础，通过 **复用** 已有的模型、策略、服务代码，新增导出功能和多平台适配功能。核心设计模式为 **工厂方法模式** 和 **适配器模式**，使用 **Flask框架** 进行Web开发。

**技术栈**：Python + Flask + python-docx + HTML5 Canvas + 响应式CSS

**核心功能**：
1. 将习题直接转成Word格式输出（python-docx）
2. 用柱状图、饼图显示练习结果（Canvas API）
3. 用户通过浏览器获取习题，在线练习（Flask Web服务器）
4. 编写可直接在手机上练习口算的程序（响应式HTML5）
5. 使用设计模式：工厂方法模式、适配器模式
6. 使用Flask框架进行开发

---

## 二、检查要点说明

### 2.1 基于OOP和数据库基础上开发

本实验复用了前序实验的OOP架构：
- **模型层**：`Question`、`Exercise`、`Answer`、`ExerciseResult`（复用实验7的模型类）
- **策略层**：`OperationStrategy`(ABC)、`AdditionStrategy`、`SubtractionStrategy`（策略模式）
- **服务层**：`ExerciseService`（生成练习题）、`GradingService`（批改答案）

在此基础上新增：
- **导出器层**：`ExerciseExporter`(ABC) → `WordExporter`、`CsvExporter`、`HtmlExporter`
- **工厂层**：`ExporterFactory`（工厂方法模式）
- **适配器层**：`ExerciseAdapter`(ABC) → `WebExerciseAdapter`、`MobileExerciseAdapter`

### 2.2 把习题直接转成Word格式输出

`src/exporter/word_exporter.py` 使用 **python-docx** 库生成 `.docx` 文件：

- 标题：口算练习题（居中，Heading样式）
- 练习信息：类型、题数、加法/减法数量
- 题目表格：序号 + 算式（Table Grid样式）
- 答案页：序号 + 正确答案（分页显示）

```python
exporter = ExporterFactory.create_exporter('word')
exporter.export(exercise, 'output.docx')
```

### 2.3 用柱状图、饼图显示练习结果

`static/js/chart.js` 使用 **原生Canvas API** 绘制图表（不依赖第三方库）：

1. **柱状图**：各题正确率（渐变色，根据正确率显示绿/黄/红）
2. **饼图**：整体正确率（环形图，中心显示百分比）
3. **对比柱状图**：加法 vs 减法正确率（圆角矩形，彩色渐变）

### 2.4 用户通过浏览器获取习题，在线练习

Flask Web服务器（端口5008）提供：
- `/practice` 在线练习页面
- `/api/exercise` 通过Web适配器获取JSON格式习题
- `/api/grade` 批改答案API

### 2.5 编写可直接在手机上练习口算的程序

`/mobile` 移动端练习页面，特点：
- **响应式CSS**（`static/css/mobile.css`）：适配不同屏幕尺寸（768px/480px断点）
- **触摸友好**：大按钮（16px padding）、大字体（32px题目）、数字键盘输入
- **移动端适配器**（`MobileExerciseAdapter`）：数据格式更紧凑，减少传输量
  - 字段名缩短：`n`=序号, `q`=题目, `a`=答案
  - 题目紧凑：`"15+23="` 代替 `"15 + 23 = "`

### 2.6 基于模式的设计

#### 工厂方法模式（Factory Method Pattern）

**意图**：定义创建对象的接口，让子类决定实例化哪个类。

**应用**：`ExporterFactory` 根据格式名称创建导出器：

```
┌──────────────────────┐
│  ExerciseExporter    │  ◄── 抽象产品（ABC）
│  (ABC)               │
│  +export()           │
│  +get_format()       │
│  +get_file_extension()│
└──────────┬───────────┘
           │
    ┌──────┼───────────────────┐
    ▼      ▼                   ▼
┌────────┐┌────────┐      ┌──────────┐
│ Word   ││ CSV    │      │ HTML     │  ◄── 具体产品
│Exporter││Exporter│      │ Exporter │
└────────┘└────────┘      └──────────┘
               ▲
               │ creates
    ┌──────────┴───────────┐
    │  ExporterFactory     │  ◄── 工厂
    │  +create_exporter()  │
    │  +get_supported_formats()│
    │  +register_exporter()│  ◄── 扩展点
    └──────────────────────┘
```

**优点**：
- 调用方只需指定格式名称，无需知道具体类
- 新增格式只需注册新导出器，符合开闭原则
- 统一管理导出器创建逻辑

#### 适配器模式（Adapter Pattern）

**意图**：将一个类的接口转换成客户希望的另一个接口。

**应用**：将 `Exercise` 对象适配为不同平台的JSON格式：

```
┌──────────────────────┐
│  ExerciseAdapter     │  ◄── 目标接口（ABC）
│  (ABC)               │
│  +adapt() -> dict    │
│  +get_target_platform()│
└──────────┬───────────┘
           │
    ┌──────┼───────────────────┐
    ▼      ▼                   ▼
┌──────────┐┌──────────────┐
│ Web      ││ Mobile       │  ◄── 适配器
│ Exercise ││ Exercise     │
│ Adapter  ││ Adapter      │
└────┬─────┘└──────┬───────┘
     │ adapts       │ adapts
     ▼              ▼
┌──────────────────────────┐
│  Exercise (Adaptee)      │  ◄── 被适配者
│  - questions: List[Q]    │
│  + get_all()             │
└──────────────────────────┘
```

**Web适配器输出**（完整格式）：
```json
{
  "platform": "web",
  "type": "mixed",
  "count": 10,
  "questions": [
    {"index": 1, "operand1": 15, "operator": "+", "operand2": 23,
     "display": "15 + 23 = ", "answer": 38}
  ]
}
```

**移动端适配器输出**（紧凑格式）：
```json
{
  "platform": "mobile",
  "total": 10,
  "current": 0,
  "items": [
    {"n": 1, "q": "15+23=", "a": 38}
  ]
}
```

### 2.7 使用框架进行开发

- **Flask**：Web框架，提供路由、模板渲染、JSON响应
- **python-docx**：Word文档生成库
- **Jinja2**：HTML模板引擎（Flask内置）
- **Canvas API**：浏览器原生绘图API

### 2.8 案例的UML类图

完整UML类图见上方设计模式部分的图示。整体架构：

```
┌─────────────────────────────────────────────┐
│                 app.py (Flask)               │
│  路由层：/ /export /practice /mobile /charts │
└──────────┬──────────────────────────────────┘
           │ 使用
    ┌──────┼──────────┬─────────────┐
    ▼      ▼          ▼             ▼
┌────────┐┌────────┐┌──────────┐┌────────┐
│Service ││Factory ││ Adapter  ││Exporter│
│        ││        ││          ││        │
│Exercise││Exporter││WebAdapter││Word    │
│Service ││Factory ││Mobile    ││CSV     │
│Grading ││        ││Adapter   ││HTML    │
│Service ││        ││          ││        │
└───┬────┘└───┬────┘└────┬─────┘└───┬────┘
    │        │           │           │
    ▼        ▼           ▼           ▼
┌──────────────────────────────────────────┐
│              Model Layer                  │
│  Question  Exercise  Answer  Result       │
└──────────────────────────────────────────┘
    │
    ▼
┌──────────────────────────────────────────┐
│            Strategy Layer                 │
│  OperationStrategy(ABC)                  │
│  AdditionStrategy  SubtractionStrategy    │
└──────────────────────────────────────────┘
```

### 2.9 测试数据和单元测试

**测试文件**：
- `tests/test_exporter_factory.py`：工厂方法模式测试
  - test_create_word/csv/html_exporter：创建各格式导出器
  - test_create_case_insensitive：大小写不敏感
  - test_unsupported_format：不支持的格式抛异常
  - test_get_supported_formats：获取格式列表
  - test_register_exporter：注册新导出器
  - test_export_word/csv/html：实际导出文件验证

- `tests/test_adapters.py`：适配器模式测试
  - test_web/mobile_adapter_is_exercise_adapter：继承关系
  - test_web/mobile_adapter_platform：平台名称
  - test_web/mobile_adapter_format：数据格式正确性
  - test_mobile_adapter_compact_format：紧凑格式验证
  - test_web_vs_mobile_difference：两种适配器输出差异

### 2.10 Git代码管理

使用Git版本管理，`.gitignore` 忽略导出文件和Python缓存。

---

## 三、文件结构

```
exp8-reuse/
├── app.py                              # Flask主应用（端口5008）
├── src/
│   ├── model/                          # 模型层（复用）
│   │   ├── question.py
│   │   ├── exercise.py
│   │   ├── answer.py
│   │   └── exercise_result.py
│   ├── strategy/                       # 策略层（复用）
│   │   ├── operation_strategy.py       # ABC
│   │   ├── addition_strategy.py
│   │   └── subtraction_strategy.py
│   ├── service/                        # 服务层（复用）
│   │   ├── exercise_service.py
│   │   └── grading_service.py
│   ├── exporter/                       # 导出器层（新增）
│   │   ├── exercise_exporter.py        # ABC抽象产品
│   │   ├── word_exporter.py            # Word导出（python-docx）
│   │   ├── csv_exporter.py             # CSV导出
│   │   └── html_exporter.py            # HTML导出
│   ├── factory/                        # 工厂层（新增）
│   │   └── exporter_factory.py         # 工厂方法模式
│   └── adapter/                        # 适配器层（新增）
│       ├── exercise_adapter.py         # ABC目标接口
│       ├── web_exercise_adapter.py     # Web适配器
│       └── mobile_exercise_adapter.py  # 移动端适配器
├── templates/                          # HTML模板
│   ├── base.html
│   ├── index.html                      # 首页导航
│   ├── export.html                     # 导出页面
│   ├── practice.html                   # 在线练习
│   ├── mobile.html                     # 移动端练习
│   └── charts.html                     # 图表展示
├── static/
│   ├── css/
│   │   ├── style.css                   # 主样式
│   │   └── mobile.css                  # 移动端响应式样式
│   └── js/
│       ├── app.js                      # 通用工具
│       ├── chart.js                    # Canvas图表绘制
│       ├── practice.js                 # 在线练习逻辑
│       └── mobile.js                   # 移动端逻辑
├── tests/                              # 单元测试
│   ├── test_exporter_factory.py
│   └── test_adapters.py
├── exports/                            # 导出文件存放目录
│   └── .gitkeep
├── README.md
├── run.bat
└── .gitignore
```

---

## 四、运行方式

```bash
# 方式1：使用run.bat
双击 run.bat

# 方式2：命令行运行
python app.py

# 访问地址
http://127.0.0.1:5008
```

### 运行测试
```bash
cd tests
python test_exporter_factory.py
python test_adapters.py
```

### Python环境
- Python路径：`C:\Users\NewUser\.workbuddy\binaries\python\envs\default\Scripts\python.exe`
- 依赖：flask, python-docx

---

## 五、功能页面说明

| 页面 | URL | 说明 |
|------|-----|------|
| 首页 | `/` | 功能导航 + 设计模式说明 |
| 导出 | `/export` | 选择格式（Word/CSV/HTML），点击导出，下载文件 |
| 在线练习 | `/practice` | Web适配器获取习题，逐题作答，自动批改 |
| 移动端 | `/mobile` | 响应式设计，移动端适配器获取紧凑数据 |
| 图表 | `/charts` | Canvas绘制柱状图（各题正确率）和饼图（整体正确率） |
