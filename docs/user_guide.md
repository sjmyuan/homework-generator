# 用户使用指南

## 安装

```bash
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## 快速开始

```bash
# 加减法，范围 1-50，30 题
python src/main.py --ops +,- --range 1 50

# 四则运算，范围 1-100，2 份，带预览
python src/main.py --ops +,-,*,/ --range 1 100 --count 30 --sets 2 --preview
```

## 参数详解

### `--ops`（必填）
指定运算类型，用英文逗号分隔：
- `+` 加法
- `-` 减法（结果保证非负）
- `*` 乘法
- `/` 除法（保证整除且除数非零）

示例：`--ops +,-` 或 `--ops +,-,*,/`

### `--range MIN MAX`（必填）
操作数的取值范围（含两端）。最小值不能为负数。

示例：`--range 1 100`

### `--count`（默认: 30）
每份题目的数量。

### `--sets`（默认: 1）
生成的份数。多份时每份有独立题目页和答案页。

### `--rows` / `--cols`（默认: 5 / 6）
PDF 网格的行数和列数，`rows × cols` 必须 ≥ `count`。

### `--output`（默认: worksheet.pdf）
输出 PDF 文件名，保存在当前目录下。

### `--preview`
生成前先预览 5 道样题，询问是否继续。

## 输出说明

每份包含两页：
1. **题目页**：`a 运算符 b =`（留空填写）
2. **答案页**：`a 运算符 b = 结果`

## 常见问题

**Q: 提示"题目不足"怎么办？**
扩大 `--range`，减少 `--count`，或增加运算类型种数。

**Q: 如何生成乘法口诀练习？**
```bash
python src/main.py --ops '*' --range 1 9 --count 30
```
