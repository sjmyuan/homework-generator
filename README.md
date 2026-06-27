# 小学生数学题生成器

帮助家长和老师快速生成定制化的数学练习题PDF文件。

## 安装

```bash
# 1. 创建虚拟环境（推荐）
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 2. 安装依赖
pip install -r requirements.txt
```

## 使用

```bash
# 基础用法
python src/main.py --ops +,- --range 1 50 --count 30

# 带预览的完整用法
python src/main.py --ops +,-,*,/ --range 1 100 --count 30 --sets 2 --preview

# 自定义输出文件名
python src/main.py --ops +,- --range 1 100 --count 30 --output my_worksheet.pdf
```

## 参数说明

| 参数 | 说明 | 默认值 |
|------|------|--------|
| `--ops` | 运算类型，逗号分隔（+,-,*,/） | 必填 |
| `--range MIN MAX` | 数值范围 | 必填 |
| `--count` | 每份题数 | 30 |
| `--sets` | 份数 | 1 |
| `--rows` | PDF 网格行数 | 5 |
| `--cols` | PDF 网格列数 | 6 |
| `--output` | 输出文件名 | worksheet.pdf |
| `--preview` | 生成前显示预览 | 否 |

## 开发

```bash
# 格式化代码
black src/ tests/

# 类型检查
mypy src/

# 运行测试
pytest tests/ -v
```

## 系统要求

- Python 3.8+
- 内存 < 50MB
