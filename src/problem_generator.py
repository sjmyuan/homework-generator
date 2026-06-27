import random
from typing import List, Optional, Set

from .utils import Config, GenerationError, InsufficientProblemsError, Problem

_VALID_OPERATORS = {"+", "-", "*", "/"}


class ProblemGenerator:
    def __init__(self, config: Config) -> None:
        self.config = config
        self._seen_expressions: Set[str] = set()

    def _make_problem(self) -> Optional[Problem]:
        op = random.choice(self.config.operations)
        lo, hi = self.config.min_value, self.config.max_value

        if op == "/":
            # b must be non-zero and a must be divisible by b
            b = random.randint(max(lo, 1), hi)
            k_min = max(1, -(-lo // b))  # ceil(lo / b)
            k_max = hi // b
            if k_min > k_max:
                return None
            a = b * random.randint(k_min, k_max)
        else:
            a = random.randint(lo, hi)
            b = random.randint(lo, hi)
            if op == "-" and a < b:
                a, b = b, a

        result = _compute(a, op, b)
        if result is None:
            return None

        expression = f"{a} {op} {b}"
        if expression in self._seen_expressions:
            return None

        self._seen_expressions.add(expression)
        return Problem(operand1=a, operator=op, operand2=b, result=result, expression=expression)

    def generate_problems(self, count: int) -> List[Problem]:
        problems: List[Problem] = []
        max_attempts = count * 200

        for _ in range(max_attempts):
            if len(problems) >= count:
                break
            problem = self._make_problem()
            if problem is not None:
                problems.append(problem)

        if len(problems) < count:
            raise InsufficientProblemsError(
                f"只能生成 {len(problems)} 道不重复的题目，需要 {count} 道。"
                "请扩大数值范围或减少题目数量。"
            )
        return problems

    def generate_sample(self, count: int = 5) -> List[Problem]:
        """生成样本题目用于预览，不影响主生成器的去重状态。"""
        saved = set(self._seen_expressions)
        self._seen_expressions = set()
        try:
            return self.generate_problems(count)
        except InsufficientProblemsError:
            raise
        finally:
            self._seen_expressions = saved


def _compute(a: int, op: str, b: int) -> Optional[int]:
    if op == "+":
        return a + b
    if op == "-":
        return a - b
    if op == "*":
        return a * b
    if op == "/":
        if b == 0 or a % b != 0:
            return None
        return a // b
    return None
