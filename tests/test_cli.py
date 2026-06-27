import pytest

from src.cli import parse_args
from src.utils import ConfigurationError


class TestParseArgs:
    def test_basic_valid_args(self):
        config, preview = parse_args(["--ops", "+,-", "--range", "1", "50"])
        assert config.operations == ["+", "-"]
        assert config.min_value == 1
        assert config.max_value == 50
        assert config.problems_per_set == 30
        assert config.number_of_sets == 1
        assert preview is False

    def test_preview_flag(self):
        _, preview = parse_args(["--ops", "+", "--range", "1", "10", "--preview"])
        assert preview is True

    def test_custom_count_and_sets(self):
        config, _ = parse_args(
            ["--ops", "+", "--range", "1", "100", "--count", "20", "--sets", "3"]
        )
        assert config.problems_per_set == 20
        assert config.number_of_sets == 3

    def test_custom_rows_cols(self):
        config, _ = parse_args(
            [
                "--ops",
                "+",
                "--range",
                "1",
                "100",
                "--rows",
                "4",
                "--cols",
                "5",
                "--count",
                "20",
            ]
        )
        assert config.rows == 4
        assert config.cols == 5

    def test_output_filename_sanitized(self):
        config, _ = parse_args(
            ["--ops", "+", "--range", "1", "10", "--output", "../evil.pdf"]
        )
        assert config.output == "evil.pdf"

    def test_output_directory_path_preserved(self):
        config, _ = parse_args(
            ["--ops", "+", "--range", "1", "10", "--output", "output/worksheet.pdf"]
        )
        assert config.output == "output/worksheet.pdf"

    def test_invalid_operation_raises(self):
        with pytest.raises(ConfigurationError):
            parse_args(["--ops", "+,x", "--range", "1", "10"])

    def test_invalid_range_equal_raises(self):
        with pytest.raises(ConfigurationError):
            parse_args(["--ops", "+", "--range", "10", "10"])

    def test_invalid_range_reversed_raises(self):
        with pytest.raises(ConfigurationError):
            parse_args(["--ops", "+", "--range", "50", "10"])

    def test_negative_min_raises(self):
        with pytest.raises(ConfigurationError):
            parse_args(["--ops", "+", "--range", "-1", "10"])

    def test_grid_smaller_than_count_is_allowed(self):
        # Grid capacity < count is valid; extra problems overflow to additional pages
        config, _ = parse_args(
            [
                "--ops",
                "+",
                "--range",
                "1",
                "100",
                "--rows",
                "2",
                "--cols",
                "2",
                "--count",
                "30",
            ]
        )
        assert config.problems_per_set == 30
        assert config.rows == 2
        assert config.cols == 2

    def test_all_operations(self):
        config, _ = parse_args(["--ops", "+,-,*,/", "--range", "1", "100"])
        assert set(config.operations) == {"+", "-", "*", "/"}
