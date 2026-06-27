"""基础用法示例。"""

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from src.problem_generator import ProblemGenerator
from src.pdf_renderer import PDFRenderer
from src.utils import Config, WorksheetSet

# 配置：加减法，范围 1-50，每份 30 题，共 1 份
config = Config(
    operations=["+", "-"],
    min_value=1,
    max_value=50,
    problems_per_set=30,
    number_of_sets=1,
    rows=5,
    cols=6,
    output="example_worksheet.pdf",
)

generator = ProblemGenerator(config)
problems = generator.generate_problems(config.problems_per_set)
worksheet_sets = [WorksheetSet(problems=problems)]

renderer = PDFRenderer(config)
output = renderer.render_worksheets(worksheet_sets, config.output)
print(f"已生成: {output}")
