# 小学生数学题生成器 - 软件架构设计文档

## 概述

本文档详细描述了小学生数学题生成器的完整软件架构设计，涵盖系统架构、技术栈、数据模型、接口规范、部署策略和项目结构。该工具旨在帮助家长和老师快速生成定制化的数学练习题PDF文件。

## 1. 系统架构

### 架构概览

系统采用三层架构设计：
- **命令行交互层**：处理用户输入、参数解析和预览功能
- **核心业务逻辑层**：负责题目生成、去重和约束验证  
- **输出渲染层**：负责PDF格式化和文件输出

### C4 Context Diagram

```plantuml
@startuml
title 小学生数学题生成器 - 系统上下文

actor "用户\n(家长/老师)" as User

rectangle "小学生数学题生成器" {
  [命令行接口] as CLI
  [题目生成引擎] as Generator
  [PDF渲染引擎] as Renderer
}

User --> CLI : 提供参数并确认
CLI --> Generator : 传递配置参数
Generator --> CLI : 返回预览题目
CLI --> Renderer : 触发PDF生成
Renderer --> User : 输出PDF文件

note right of User
  用户通过命令行指定:
  - 运算类型 (--ops)
  - 数值范围 (--range)
  - 每份题数 (--count)
  - 份数 (--sets)
end note
@enduml
```

### 核心组件

- **ArgumentParser**: 解析命令行参数
- **PreviewManager**: 管理题目预览功能
- **ProblemGenerator**: 核心题目生成算法
- **DeduplicationService**: 确保题目不重复
- **ConstraintValidator**: 验证运算约束（减法非负、除法整除）
- **PDFLayoutEngine**: A4页面网格布局

## 2. 技术栈

### 核心技术选择

| 类别 | 技术 | 版本 | 选择理由 |
|------|------|------|----------|
| **编程语言** | Python | 3.8+ | 简洁易读，丰富的数学和文件处理库 |
| **命令行框架** | argparse | 内置 | Python标准库，无需额外依赖 |
| **PDF生成** | fpdf2 | 2.7+ | 轻量级，支持Unicode中文，A4布局简单 |
| **测试框架** | pytest | 7.0+ | 简洁语法，优秀的fixture支持 |

### 辅助工具

- **代码格式化**: black
- **类型检查**: mypy  
- **依赖管理**: pip + requirements.txt
- **虚拟环境**: venv

## 3. 数据模型

### 核心数据结构

#### Problem (题目)
```python
class Problem:
    operand1: int      # 第一个操作数
    operator: str      # 运算符 ('+', '-', '*', '/')
    operand2: int      # 第二个操作数
    result: int        # 计算结果
    expression: str    # 题目字符串表示
```

#### Config (配置)
```python
class Config:
    operations: list[str]     # 运算类型列表
    min_value: int           # 计算结果范围最小值
    max_value: int           # 计算结果范围最大值
    problems_per_set: int    # 每份题数
    number_of_sets: int      # 份数
    rows: int = 5            # PDF布局行数
    cols: int = 6            # PDF布局列数
```

#### WorksheetSet (作业集)
```python
class WorksheetSet:
    problems: list[Problem]  # 题目列表
    id: Optional[int]        # 作业集ID
```

### 运算约束规则

| 运算类型 | 约束条件 | 生成逻辑 |
|----------|----------|----------|
| 加法 (+) | 结果在 [min, max] | 先取结果 r，再随机分裂为 a + b = r |
| 减法 (-) | 结果在 [min, max]，结果非负 | 先取结果 r，再取 b，尔 a = b + r |
| 乘法 (*) | 结果在 [min, max] | 先取结果 r，再随机选因子对 (a, b)， a×b = r |
| 除法 (/) | 结果在 [min, max]，整除且除数非零 | 先取结果 r，再取 b，尔 a = b×r |

## 4. 接口规范

### 命令行接口

#### 参数说明
```bash
math-worksheet-generator [OPTIONS]

--ops OPERATIONS        # 运算类型，如: --ops +,-,*,/
--range MIN MAX         # 计算结果的取值范围，如: --range 1 20
--count COUNT           # 每份题数（默认: 30）
--sets SETS             # 份数（默认: 1）
--rows ROWS             # PDF网格行数（默认: 5）
--cols COLS             # PDF网格列数（默认: 6）
--output FILENAME       # 输出文件名（默认: worksheet.pdf）
--preview               # 显示预览后询问是否继续
```

#### 使用示例
```bash
# 基础用法
python src/main.py --ops +,- --range 1 50 --count 30

# 带预览的完整用法  
python src/main.py --ops +,-,*,/ --range 1 100 --count 30 --sets 2 --preview
```

### 内部模块接口

#### ProblemGenerator 接口
```python
def generate_problems(self, count: int) -> list[Problem]
def generate_sample(self, count: int = 5) -> list[Problem]
```

#### PDFRenderer 接口  
```python
def render_worksheets(self, worksheet_sets: list[WorksheetSet], output_path: str) -> str
```

### 错误处理

- **ConfigurationError**: 配置参数错误
- **GenerationError**: 题目生成错误  
- **InsufficientProblemsError**: 题目不足错误
- **RenderingError**: PDF渲染错误

## 5. 部署架构

### 本地运行模式

由于仅考虑本地运行，部署架构简化为：

#### 安装步骤
```bash
# 1. 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate

# 2. 安装依赖
pip install -r requirements.txt

# 3. 直接运行
python src/main.py --ops +,- --range 1 50 --count 30
```

#### 系统要求
- **Python版本**: 3.8+
- **操作系统**: Windows/macOS/Linux
- **内存需求**: < 50MB RAM
- **存储需求**: < 10MB 程序大小

### 安全考虑
- 所有命令行参数经过严格验证
- 输出文件名限制防止路径遍历
- 数值范围限制防止内存溢出

## 6. 仓库结构

```
math-worksheet-generator/
├── README.md                 # 项目说明文档
├── requirements.txt          # Python依赖列表
├── .gitignore                # Git忽略文件
│
├── src/                      # 源代码目录
│   ├── main.py               # 主程序入口点
│   ├── cli.py                # 命令行接口实现
│   ├── problem_generator.py  # 题目生成核心逻辑
│   ├── pdf_renderer.py       # PDF渲染引擎
│   └── utils.py              # 工具函数
│
├── tests/                    # 测试代码目录
│   ├── test_cli.py           # 命令行接口测试
│   ├── test_problem_generator.py  # 题目生成器测试
│   └── test_pdf_renderer.py  # PDF渲染器测试
│
├── examples/                 # 使用示例
│   └── basic_usage.py        # 基础用法示例
│
└── docs/                     # 文档目录
    └── user_guide.md         # 用户使用指南
```

### 本地开发工作流

```bash
# 格式化代码
black src/ tests/

# 运行测试
pytest tests/ -v

# 直接使用
python src/main.py --ops +,- --range 1 50 --count 30 --preview
```