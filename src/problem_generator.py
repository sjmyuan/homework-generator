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

        if op == "+":
            # a + b = r; all of a, b, r must be in [lo, hi]
            # Since a >= lo and b >= lo, r = a+b >= 2*lo
            r_lo = 2 * lo
            if r_lo > hi:
                return None
            r = random.randint(r_lo, hi)
            # a in [lo, r-lo] ensures b = r-a is also in [lo, r-lo]
            if r - lo < lo:
                return None
            a = random.randint(lo, r - lo)
            b = r - a
        elif op == "-":
            # a - b = r; all of a, b, r must be in [lo, hi]; a = b + r
            # b >= lo and r >= lo => a = b+r >= 2*lo
            # a <= hi => b <= hi - r; b >= lo => r <= hi - lo
            r_hi = hi - lo
            if r_hi < lo:
                return None
            r = random.randint(lo, r_hi)
            b_hi = hi - r
            if b_hi < lo:
                return None
            b = random.randint(lo, b_hi)
            a = b + r
        elif op == "*":
            # a * b = r; all of a, b, r must be in [lo, hi]
            lo_eff = max(lo, 1)  # factors must be at least 1
            r_lo = lo_eff * lo_eff
            if r_lo > hi:
                return None
            r = random.randint(r_lo, hi)
            # Find divisors d of r where both d and r//d are in [lo_eff, hi]
            divisors = [
                d for d in range(lo_eff, int(r**0.5) + 1)
                if r % d == 0 and lo_eff <= r // d <= hi
            ]
            if not divisors:
                return None
            a = random.choice(divisors)
            b = r // a
        elif op == "/":
            # a / b = r; all of a, b, r must be in [lo, hi]; a = b * r
            # b >= 1 (no division by zero), b >= lo
            b_lo = max(lo, 1)
            r_lo = max(lo, 1)
            # a = b*r <= hi => b <= hi//r => r <= hi//b_lo
            r_hi = hi // b_lo
            if r_hi < r_lo:
                return None
            r = random.randint(r_lo, r_hi)
            b_hi = hi // r
            if b_hi < b_lo:
                return None
            b = random.randint(b_lo, b_hi)
            a = b * r
        else:
            return None

        result = _compute(a, op, b)
        if result is None:
            return None

        expression = f"{a} {op} {b}"
        if expression in self._seen_expressions:
            return None

        self._seen_expressions.add(expression)
        return Problem(
            operand1=a, operator=op, operand2=b, result=result, expression=expression
        )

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
