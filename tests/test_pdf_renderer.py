import os
import pytest

from src.pdf_renderer import PDFRenderer
from src.utils import Config, Problem, WorksheetSet


def _make_config(**kwargs):
    defaults = dict(
        operations=["+"],
        min_value=1,
        max_value=20,
        problems_per_set=6,
        number_of_sets=1,
        rows=2,
        cols=3,
        output="worksheet.pdf",
    )
    defaults.update(kwargs)
    return Config(**defaults)


def _make_worksheet(n: int = 6, set_id=None) -> WorksheetSet:
    problems = [
        Problem(operand1=i, operator="+", operand2=i, result=i * 2, expression=f"{i} + {i}")
        for i in range(1, n + 1)
    ]
    return WorksheetSet(problems=problems, id=set_id)


class TestRenderWorksheets:
    def test_creates_pdf_file(self, tmp_path):
        config = _make_config(output="test.pdf")
        renderer = PDFRenderer(config)
        ws = _make_worksheet()
        output = renderer.render_worksheets([ws], str(tmp_path / "test.pdf"))
        assert output.endswith(".pdf")
        assert os.path.exists(output)

    def test_output_filename_sanitized(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        config = _make_config(output="out.pdf")
        renderer = PDFRenderer(config)
        ws = _make_worksheet()
        output = renderer.render_worksheets([ws], "../traversal.pdf")
        assert output == "traversal.pdf"
        assert os.path.exists(output)

    def test_multiple_sets_produce_pdf(self, tmp_path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        config = _make_config(number_of_sets=2, output="multi.pdf")
        renderer = PDFRenderer(config)
        sets = [_make_worksheet(set_id=1), _make_worksheet(set_id=2)]
        output = renderer.render_worksheets(sets, "multi.pdf")
        assert os.path.exists(output)
