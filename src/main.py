import sys
import os

# Allow running as `python src/main.py` or `python -m src.main`
if __name__ == "__main__" and __package__ is None:
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from src.cli import confirm_generation, parse_args, show_preview
    from src.problem_generator import ProblemGenerator
    from src.pdf_renderer import PDFRenderer
    from src.utils import (
        ConfigurationError,
        GenerationError,
        RenderingError,
        WorksheetSet,
    )
else:
    from .cli import confirm_generation, parse_args, show_preview
    from .problem_generator import ProblemGenerator
    from .pdf_renderer import PDFRenderer
    from .utils import ConfigurationError, GenerationError, RenderingError, WorksheetSet


def main() -> None:
    try:
        config, preview = parse_args()
    except ConfigurationError as exc:
        print(f"配置错误: {exc}", file=sys.stderr)
        sys.exit(1)

    generator = ProblemGenerator(config)

    if preview:
        try:
            sample = generator.generate_sample(count=5)
        except GenerationError as exc:
            print(f"预览生成失败: {exc}", file=sys.stderr)
            sys.exit(1)
        show_preview(sample)
        if not confirm_generation():
            print("已取消。")
            return

    try:
        worksheet_sets = []
        for set_id in range(1, config.number_of_sets + 1):
            problems = ProblemGenerator(config).generate_problems(config.problems_per_set)
            worksheet_sets.append(
                WorksheetSet(
                    problems=problems,
                    id=set_id if config.number_of_sets > 1 else None,
                )
            )
    except GenerationError as exc:
        print(f"题目生成失败: {exc}", file=sys.stderr)
        sys.exit(1)

    renderer = PDFRenderer(config)
    try:
        output_path = renderer.render_worksheets(worksheet_sets, config.output)
    except RenderingError as exc:
        print(f"PDF 渲染失败: {exc}", file=sys.stderr)
        sys.exit(1)

    total = config.problems_per_set * config.number_of_sets
    print(f"已生成 {config.number_of_sets} 份，共 {total} 道题 -> {output_path}")


if __name__ == "__main__":
    main()
