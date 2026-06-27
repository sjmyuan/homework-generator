from dataclasses import dataclass, field
from typing import List, Optional


class ConfigurationError(Exception):
    """配置参数错误。"""

    pass


class GenerationError(Exception):
    """题目生成错误。"""

    pass


class InsufficientProblemsError(GenerationError):
    """题目不足错误：无法生成足够数量的不重复题目。"""

    pass


class RenderingError(Exception):
    """PDF 渲染错误。"""

    pass


@dataclass
class Problem:
    operand1: int
    operator: str
    operand2: int
    result: int
    expression: str


@dataclass
class Config:
    operations: List[str]
    min_value: int
    max_value: int
    problems_per_set: int
    number_of_sets: int
    rows: int = 5
    cols: int = 6
    output: str = "worksheet.pdf"


@dataclass
class WorksheetSet:
    problems: List[Problem]
    id: Optional[int] = None
