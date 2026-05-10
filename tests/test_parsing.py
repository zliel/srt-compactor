import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from srt_compactor import Subtitle, parse_srt, write_srt


class TestParseSrt:
    def test_parses_single_subtitle(self):
        content = "1\n00:00:01,000 --> 00:00:02,000\nHello world"
        result = parse_srt(content)
        assert len(result) == 1
        assert result[0].index == 1
        assert result[0].start_time == "00:00:01,000"
        assert result[0].end_time == "00:00:02,000"
        assert result[0].text == "Hello world"
        assert result[0].start_ms == 1000
        assert result[0].end_ms == 2000

    def test_parses_multiple_subtitles(self):
        content = (
            "1\n00:00:01,000 --> 00:00:02,000\nHello\n\n"
            "2\n00:00:03,000 --> 00:00:04,000\nWorld"
        )
        result = parse_srt(content)
        assert len(result) == 2
        assert result[0].text == "Hello"
        assert result[1].text == "World"
        assert result[1].start_ms == 3000

    def test_skips_malformed_block(self):
        content = (
            "1\n00:00:01,000 --> 00:00:02,000\nHello\n\n"
            "2\nNot a time line\nOops\n\n"
            "3\n00:00:05,000 --> 00:00:06,000\nWorld"
        )
        result = parse_srt(content)
        assert len(result) == 2
        assert result[0].text == "Hello"
        assert result[1].text == "World"

    def test_handles_empty_content(self):
        assert parse_srt("") == []

    def test_applies_normalize_caps(self):
        content = "1\n00:00:01,000 --> 00:00:02,000\nHELLO WORLD"
        result = parse_srt(content)
        assert len(result) == 1
        assert result[0].text == "Hello world"


class TestWriteSrt:
    def test_writes_single_subtitle(self):
        sub = Subtitle(
            index=1,
            start_time="00:00:01,000",
            end_time="00:00:02,000",
            text="Hello",
            start_ms=1000,
            end_ms=2000,
        )
        expected = "1\n00:00:01,000 --> 00:00:02,000\nHello\n"
        assert write_srt([sub]) == expected

    def test_writes_multiple_subtitles(self):
        subs = [
            Subtitle(
                index=1,
                start_time="00:00:01,000",
                end_time="00:00:02,000",
                text="Hello",
                start_ms=1000,
                end_ms=2000,
            ),
            Subtitle(
                index=2,
                start_time="00:00:03,000",
                end_time="00:00:04,000",
                text="World",
                start_ms=3000,
                end_ms=4000,
            ),
        ]
        expected = (
            "1\n00:00:01,000 --> 00:00:02,000\nHello\n"
            "\n"
            "2\n00:00:03,000 --> 00:00:04,000\nWorld\n"
        )
        assert write_srt(subs) == expected

    def test_empty_list(self):
        assert write_srt([]) == ""
