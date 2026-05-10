import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from srt_compactor import (
    Subtitle,
    merge_text_with_punctuation,
    get_last_punctuation,
    should_capitalize_after,
    reindex_subtitles,
    merge_subtitles,
)


class TestMergeTextWithPunctuation:
    def test_merges_two_sentences(self):
        result = merge_text_with_punctuation("Hello.", "World")
        assert result == "Hello. World"

    def test_merges_with_comma(self):
        result = merge_text_with_punctuation("Hello,", "world")
        assert result == "Hello, world"

    def test_merges_with_question_mark(self):
        result = merge_text_with_punctuation("What?", "Next")
        assert result == "What? Next"

    def test_handles_first_empty(self):
        assert merge_text_with_punctuation("", "Hello") == "Hello"

    def test_handles_second_empty(self):
        assert merge_text_with_punctuation("Hello", "") == "Hello"

    def test_handles_both_empty(self):
        assert merge_text_with_punctuation("", "") == ""

    def test_handles_exclamation(self):
        result = merge_text_with_punctuation("Wow!", "Amazing")
        assert result == "Wow! Amazing"


class TestGetLastPunctuation:
    def test_returns_period(self):
        assert get_last_punctuation("Hello.") == "."

    def test_returns_question_mark(self):
        assert get_last_punctuation("What?") == "?"

    def test_returns_comma(self):
        assert get_last_punctuation("Hello,") == ","

    def test_returns_exclamation(self):
        assert get_last_punctuation("Wow!") == "!"

    def test_no_punctuation_returns_empty(self):
        assert get_last_punctuation("Hello") == ""

    def test_empty_string(self):
        assert get_last_punctuation("") == ""


class TestShouldCapitalizeAfter:
    def test_period(self):
        assert should_capitalize_after(".") is True

    def test_question_mark(self):
        assert should_capitalize_after("?") is True

    def test_exclamation(self):
        assert should_capitalize_after("!") is True

    def test_comma(self):
        assert should_capitalize_after(",") is False

    def test_colon(self):
        assert should_capitalize_after(":") is False

    def test_semicolon(self):
        assert should_capitalize_after(";") is False

    def test_empty(self):
        assert should_capitalize_after("") is False


class TestReindexSubtitles:
    def test_reindexes_from_one(self):
        subs = [
            Subtitle(
                index=5,
                start_time="00:00:01,000",
                end_time="00:00:02,000",
                text="Hello",
                start_ms=1000,
                end_ms=2000,
            ),
            Subtitle(
                index=10,
                start_time="00:00:02,000",
                end_time="00:00:03,000",
                text="World",
                start_ms=2000,
                end_ms=3000,
            ),
            Subtitle(
                index=99,
                start_time="00:00:03,000",
                end_time="00:00:04,000",
                text="Test",
                start_ms=3000,
                end_ms=4000,
            ),
        ]
        reindex_subtitles(subs)
        assert subs[0].index == 1
        assert subs[1].index == 2
        assert subs[2].index == 3

    def test_reindexes_single(self):
        subs = [
            Subtitle(
                index=42,
                start_time="00:00:01,000",
                end_time="00:00:02,000",
                text="Alone",
                start_ms=1000,
                end_ms=2000,
            ),
        ]
        reindex_subtitles(subs)
        assert subs[0].index == 1

    def test_empty_list_does_nothing(self):
        reindex_subtitles([])


class TestMergeSubtitles:
    def test_no_merge_when_gap_exceeds_threshold(self):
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
                start_time="00:00:04,000",
                end_time="00:00:05,000",
                text="World",
                start_ms=4000,
                end_ms=5000,
            ),
        ]
        result = merge_subtitles(subs)
        assert len(result) == 2
        assert result[0].text == "Hello"
        assert result[1].text == "World"

    def test_merges_close_subtitles(self):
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
                start_time="00:00:02,500",
                end_time="00:00:03,500",
                text="World",
                start_ms=2500,
                end_ms=3500,
            ),
        ]
        result = merge_subtitles(subs)
        assert len(result) == 1
        assert result[0].text == "Hello World"
        assert result[0].start_ms == 1000
        assert result[0].end_ms == 3500

    def test_does_not_merge_exceeding_max_chars(self):
        subs = [
            Subtitle(
                index=1,
                start_time="00:00:01,000",
                end_time="00:00:02,000",
                text="A" * 50,
                start_ms=1000,
                end_ms=2000,
            ),
            Subtitle(
                index=2,
                start_time="00:00:02,500",
                end_time="00:00:03,500",
                text="B" * 50,
                start_ms=2500,
                end_ms=3500,
            ),
        ]
        result = merge_subtitles(subs)
        assert len(result) == 2

    def test_merges_three_sequential(self):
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
                start_time="00:00:02,500",
                end_time="00:00:03,500",
                text="World",
                start_ms=2500,
                end_ms=3500,
            ),
            Subtitle(
                index=3,
                start_time="00:00:04,000",
                end_time="00:00:05,000",
                text="Test",
                start_ms=4000,
                end_ms=5000,
            ),
        ]
        result = merge_subtitles(subs)
        assert len(result) == 1
        assert result[0].text == "Hello World Test"

    def test_merges_partial_chain(self):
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
                start_time="00:00:02,500",
                end_time="00:00:03,500",
                text="World",
                start_ms=2500,
                end_ms=3500,
            ),
            Subtitle(
                index=3,
                start_time="00:00:06,000",
                end_time="00:00:07,000",
                text="Test",
                start_ms=6000,
                end_ms=7000,
            ),
        ]
        result = merge_subtitles(subs)
        assert len(result) == 2
        assert result[0].text == "Hello World"
        assert result[0].end_ms == 3500
        assert result[1].text == "Test"
        assert result[1].index == 2

    def test_empty_list(self):
        assert merge_subtitles([]) == []

    def test_single_subtitle(self):
        sub = Subtitle(
            index=1,
            start_time="00:00:01,000",
            end_time="00:00:02,000",
            text="Hello",
            start_ms=1000,
            end_ms=2000,
        )
        result = merge_subtitles([sub])
        assert len(result) == 1
        assert result[0].text == "Hello"

    def test_respects_max_chars_boundary(self):
        subs = [
            Subtitle(
                index=1,
                start_time="00:00:01,000",
                end_time="00:00:02,000",
                text="A" * 39,
                start_ms=1000,
                end_ms=2000,
            ),
            Subtitle(
                index=2,
                start_time="00:00:02,500",
                end_time="00:00:03,500",
                text="B" * 40,
                start_ms=2500,
                end_ms=3500,
            ),
        ]
        result = merge_subtitles(subs)
        assert len(result) == 1

    def test_exceeds_max_chars_boundary(self):
        subs = [
            Subtitle(
                index=1,
                start_time="00:00:01,000",
                end_time="00:00:02,000",
                text="A" * 40,
                start_ms=1000,
                end_ms=2000,
            ),
            Subtitle(
                index=2,
                start_time="00:00:02,500",
                end_time="00:00:03,500",
                text="B" * 40,
                start_ms=2500,
                end_ms=3500,
            ),
        ]
        result = merge_subtitles(subs)
        assert len(result) == 2
