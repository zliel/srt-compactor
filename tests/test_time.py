import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from srt_compactor import parse_time, format_time


class TestParseTime:
    def test_parses_valid_time(self):
        assert parse_time("00:01:30,500") == 90500

    def test_parses_zero(self):
        assert parse_time("00:00:00,000") == 0

    def test_parses_hour_boundary(self):
        assert parse_time("01:00:00,000") == 3600000

    def test_invalid_format_raises_error(self):
        with pytest.raises(ValueError):
            parse_time("abc")


class TestFormatTime:
    def test_formats_zero(self):
        assert format_time(0) == "00:00:00,000"

    def test_formats_simple_time(self):
        assert format_time(90500) == "00:01:30,500"

    def test_formats_one_hour(self):
        assert format_time(3600000) == "01:00:00,000"

    def test_round_trip(self):
        for ms in [0, 1, 1000, 90500, 3600000, 3661000, 12345678]:
            assert parse_time(format_time(ms)) == ms
