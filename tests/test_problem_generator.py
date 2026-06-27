import pytest

from src.problem_generator import ProblemGenerator
from src.utils import Config, InsufficientProblemsError


def _make_config(**kwargs):
    defaults = dict(
        operations=["+", "-"],
        min_value=1,
        max_value=20,
        problems_per_set=10,
        number_of_sets=1,
    )
    defaults.update(kwargs)
    return Config(**defaults)


class TestGenerateProblems:
    def test_returns_correct_count(self):
        gen = ProblemGenerator(_make_config())
        problems = gen.generate_problems(10)
        assert len(problems) == 10

    def test_addition_results_correct(self):
        gen = ProblemGenerator(_make_config(operations=["+"]))
        for p in gen.generate_problems(10):
            assert p.result == p.operand1 + p.operand2

    def test_subtraction_result_nonnegative(self):
        gen = ProblemGenerator(_make_config(operations=["-"]))
        for p in gen.generate_problems(10):
            assert p.result >= 0
            assert p.result == p.operand1 - p.operand2

    def test_multiplication_results_correct(self):
        gen = ProblemGenerator(_make_config(operations=["*"]))
        for p in gen.generate_problems(5):
            assert p.result == p.operand1 * p.operand2

    def test_division_is_exact(self):
        gen = ProblemGenerator(_make_config(operations=["/"]))
        for p in gen.generate_problems(5):
            assert p.operand2 != 0
            assert p.operand1 % p.operand2 == 0
            assert p.result == p.operand1 // p.operand2

    def test_no_duplicate_expressions(self):
        gen = ProblemGenerator(_make_config())
        problems = gen.generate_problems(10)
        expressions = [p.expression for p in problems]
        assert len(expressions) == len(set(expressions))

    def test_all_values_within_range(self):
        for op in ["+", "-", "*", "/"]:
            gen = ProblemGenerator(
                _make_config(min_value=2, max_value=20, operations=[op])
            )
            for p in gen.generate_problems(5):
                assert 2 <= p.operand1 <= 20, (
                    f"op={op}: operand1 {p.operand1} not in [2, 20] for '{p.expression}'"
                )
                assert 2 <= p.operand2 <= 20, (
                    f"op={op}: operand2 {p.operand2} not in [2, 20] for '{p.expression}'"
                )
                assert 2 <= p.result <= 20, (
                    f"op={op}: result {p.result} not in [2, 20] for '{p.expression}'"
                )

    def test_raises_insufficient_problems(self):
        # With range [2, 2] for '+', operands must be >= 2 so a+b >= 4 > 2 = max
        gen = ProblemGenerator(_make_config(min_value=2, max_value=2, operations=["+"]))
        with pytest.raises(InsufficientProblemsError):
            gen.generate_problems(1000)


class TestGenerateSample:
    def test_sample_does_not_affect_main_state(self):
        gen = ProblemGenerator(_make_config())
        gen.generate_sample(count=3)
        # Should still be able to generate fresh problems
        problems = gen.generate_problems(10)
        assert len(problems) == 10

    def test_sample_returns_requested_count(self):
        gen = ProblemGenerator(_make_config())
        sample = gen.generate_sample(count=3)
        assert len(sample) == 3
