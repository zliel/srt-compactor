import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from srt_compactor import is_all_caps, normalize_caps, strip_lead_in


class TestIsAllCaps:
    def test_returns_true_for_all_caps(self):
        assert is_all_caps("HELLO WORLD") is True

    def test_returns_false_for_lowercase(self):
        assert is_all_caps("hello world") is False

    def test_returns_false_for_sentence_case(self):
        assert is_all_caps("Hello world") is False

    def test_handles_mixed_with_numbers(self):
        assert is_all_caps("HELLO 123 WORLD") is True

    def test_short_text_false(self):
        assert is_all_caps("Hi") is False

    def test_empty_string(self):
        assert is_all_caps("") is False

    def test_returns_true_for_all_caps_with_punctuation(self):
        assert is_all_caps("HELLO WORLD!") is True


class TestNormalizeCaps:
    def test_converts_all_caps_to_sentence_case(self):
        assert normalize_caps("HELLO WORLD") == "Hello world"

    def test_keeps_sentence_case_unchanged(self):
        assert normalize_caps("Hello world") == "Hello world"

    def test_keeps_lowercase_unchanged(self):
        assert normalize_caps("hello world") == "hello world"

    def test_empty_string(self):
        assert normalize_caps("") == ""

    def test_handles_mixed_content(self):
        assert normalize_caps("Hello WORLD") == "Hello WORLD"


class TestStripLeadIn:
    def test_strips_single_arrow(self):
        assert strip_lead_in(">>Hello") == "Hello"

    def test_strips_multiple_arrows(self):
        assert strip_lead_in(">>>>Hello") == "Hello"

    def test_strips_arrow_with_spaces(self):
        assert strip_lead_in(">>  Hello") == "Hello"

    def test_no_arrows_unchanged(self):
        assert strip_lead_in("Hello") == "Hello"

    def test_empty_string(self):
        assert strip_lead_in("") == ""
