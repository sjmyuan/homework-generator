import logging
import os
import platform
from pathlib import Path
from typing import List, Optional

from fpdf import FPDF

from .utils import Config, RenderingError, WorksheetSet

_PAGE_WIDTH = 210  # A4 mm
_PAGE_HEIGHT = 297  # A4 mm
_MARGIN = 15
_HEADER_HEIGHT = 25

# Candidate TTF/TTC fonts with CJK support, searched in order per OS
_CJK_FONT_CANDIDATES = {
    "Darwin": [
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/PingFang.ttc",
        "/Library/Fonts/Arial Unicode MS.ttf",
    ],
    "Windows": [
        "C:/Windows/Fonts/msyh.ttc",
        "C:/Windows/Fonts/simhei.ttf",
    ],
    "Linux": [
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc",
    ],
}


def _find_cjk_font() -> Optional[str]:
    for path in _CJK_FONT_CANDIDATES.get(platform.system(), []):
        if os.path.exists(path):
            return path
    return None


class PDFRenderer:
    _FONT_NAME = "CJK"

    def __init__(self, config: Config) -> None:
        self.config = config
        self._cjk_font_path = _find_cjk_font()

    def _setup_font(self, pdf: FPDF) -> str:
        """Register CJK font if available, return the font name to use."""
        if self._cjk_font_path:
            pdf.add_font(self._FONT_NAME, fname=self._cjk_font_path)
            # Register same file for bold so set_font(..., style="B") works
            pdf.add_font(self._FONT_NAME, style="B", fname=self._cjk_font_path)
            return self._FONT_NAME
        return "Helvetica"

    def render_worksheets(
        self, worksheet_sets: List[WorksheetSet], output_path: str
    ) -> str:
        # Reject path traversal; allow other relative or absolute paths
        _p = Path(output_path)
        safe_name = (_p.name if ".." in _p.parts else str(_p)) or "worksheet.pdf"
        if not safe_name.lower().endswith(".pdf"):
            safe_name += ".pdf"

        try:
            pdf = FPDF()
            pdf.set_auto_page_break(auto=False)
            font_name = self._setup_font(pdf)

            for ws in worksheet_sets:
                self._render_problems_page(pdf, ws, font_name)

            # Suppress fpdf2 font-subsetting noise (e.g. "feat NOT subset")
            fpdf_logger = logging.getLogger("fpdf")
            prev_level = fpdf_logger.level
            fpdf_logger.setLevel(logging.ERROR)
            try:
                pdf.output(safe_name)
            finally:
                fpdf_logger.setLevel(prev_level)
        except Exception as exc:
            raise RenderingError(f"PDF 渲染失败: {exc}") from exc

        return safe_name

    def _render_problems_page(
        self, pdf: FPDF, ws: WorksheetSet, font_name: str
    ) -> None:
        rows = self.config.rows
        cols = self.config.cols
        page_capacity = rows * cols
        title = f"数学练习题{_set_suffix(ws.id)}"
        for page_idx in range(0, len(ws.problems), page_capacity):
            page_problems = ws.problems[page_idx : page_idx + page_capacity]
            pdf.add_page()
            self._write_header(pdf, title, font_name)
            self._render_grid(pdf, page_problems, font_name=font_name)

    def _write_header(self, pdf: FPDF, title: str, font_name: str) -> None:
        pdf.set_font(font_name, style="B", size=14)
        pdf.set_xy(_MARGIN, _MARGIN)
        pdf.cell(0, 10, title, align="C", new_x="LMARGIN", new_y="NEXT")

    def _render_grid(self, pdf: FPDF, problems: list, font_name: str) -> None:
        rows = self.config.rows
        cols = self.config.cols
        available_w = _PAGE_WIDTH - 2 * _MARGIN
        available_h = _PAGE_HEIGHT - 2 * _MARGIN - _HEADER_HEIGHT
        cell_w = available_w / cols
        cell_h = available_h / rows

        pdf.set_font(font_name, size=11)

        for idx, problem in enumerate(problems):
            row, col = divmod(idx, cols)
            x = _MARGIN + col * cell_w
            y = _MARGIN + _HEADER_HEIGHT + row * cell_h
            text = f"{problem.expression} ="
            pdf.set_xy(x, y)
            pdf.cell(cell_w, cell_h, text, border=0, align="C")


def _set_suffix(set_id) -> str:
    return f" (第{set_id}份)" if set_id is not None else ""
