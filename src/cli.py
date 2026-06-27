import argparse
import os
import sys
from typing import List, Optional, Tuple

from .utils import Config, ConfigurationError

_VALID_OPERATIONS = {"+", "-", "*", "/"}


def parse_args(argv: Optional[List[str]] = None) -> Tuple[Config, bool]:
    parser = argparse.ArgumentParser(
        prog="math-worksheet-generator",
        description="小学生数学题生成器 - 生成数学练习题 PDF",
    )
    parser.add_argument(
        "--ops", required=True, help="运算类型，用逗号分隔，如: +,-,*,/"
    )
    parser.add_argument(
        "--range",
        nargs=2,
        type=int,
        metavar=("MIN", "MAX"),
        required=True,
        help="数值范围，如: --range 1 100",
    )
    parser.add_argument("--count", type=int, default=30, help="每份题数（默认: 30）")
    parser.add_argument("--sets", type=int, default=1, help="份数（默认: 1）")
    parser.add_argument("--rows", type=int, default=5, help="PDF 网格行数（默认: 5）")
    parser.add_argument("--cols", type=int, default=6, help="PDF 网格列数（默认: 6）")
    parser.add_argument(
        "--output", default="worksheet.pdf", help="输出文件名（默认: worksheet.pdf）"
    )
    parser.add_argument("--preview", action="store_true", help="显示预览后询问是否继续")

    args = parser.parse_args(argv)

    operations = [op.strip() for op in args.ops.split(",") if op.strip()]
    invalid_ops = set(operations) - _VALID_OPERATIONS
    if invalid_ops:
        raise ConfigurationError(f"无效的运算类型: {invalid_ops}。有效值: +, -, *, /")
    if not operations:
        raise ConfigurationError("至少需要指定一种运算类型。")

    min_val, max_val = args.range
    if min_val < 0:
        raise ConfigurationError("数值范围最小值不能为负数。")
    if min_val >= max_val:
        raise ConfigurationError("数值范围最小值必须小于最大值。")

    if args.count <= 0:
        raise ConfigurationError("每份题数必须大于 0。")
    if args.sets <= 0:
        raise ConfigurationError("份数必须大于 0。")
    if args.rows <= 0 or args.cols <= 0:
        raise ConfigurationError("PDF 网格行列数必须大于 0。")
    if args.rows * args.cols < args.count:
        raise ConfigurationError(
            f"PDF 网格容量 ({args.rows}×{args.cols}={args.rows * args.cols}) "
            f"小于每份题数 ({args.count})。请调整 --rows/--cols 或减少 --count。"
        )

    # Sanitize output filename to prevent path traversal
    output = os.path.basename(args.output) or "worksheet.pdf"

    config = Config(
        operations=operations,
        min_value=min_val,
        max_value=max_val,
        problems_per_set=args.count,
        number_of_sets=args.sets,
        rows=args.rows,
        cols=args.cols,
        output=output,
    )
    return config, args.preview


def show_preview(problems) -> None:
    print("\n===== 预览（前几道题）=====")
    for i, p in enumerate(problems, 1):
        print(f"  {i}. {p.expression} =")
    print("=" * 28)


def confirm_generation() -> bool:
    while True:
        answer = input("\n是否继续生成 PDF？[y/n]: ").strip().lower()
        if answer in ("y", "yes", "是"):
            return True
        if answer in ("n", "no", "否"):
            return False
        print("请输入 y 或 n。")
