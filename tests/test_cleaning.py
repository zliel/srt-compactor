import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from srt_compactor import (
    strip_html_tags,
    fix_hyphenation,
    strip_formatting_codes,
    remove_line_breaks,
    normalize_whitespace,
    clean_text,
)


class TestStripHtmlTags:
    def test_removes_italic_tags(self):
        assert strip_html_tags("<i>Hello</i>") == "Hello"

    def test_removes_bold_tags(self):
        assert strip_html_tags("<b>World</b>") == "World"

    def test_removes_font_tags(self):
        assert strip_html_tags('<font color="#FF0000">Red</font>') == "Red"

    def test_removes_multiple_tags(self):
        assert strip_html_tags("<i><b>Bold Italic</b></i>") == "Bold Italic"

    def test_no_tags_returns_unchanged(self):
        assert strip_html_tags("Plain text") == "Plain text"

    def test_empty_string(self):
        assert strip_html_tags("") == ""

    def test_tag_with_attributes(self):
        assert strip_html_tags('<font face="Arial" size="12">Text</font>') == "Text"

    def test_preserves_angle_brackets_that_are_not_tags(self):
        assert strip_html_tags("5 < 10") == "5 < 10"


class TestFixHyphenation:
    def test_rejoins_hyphenated_word(self):
        assert fix_hyphenation("incom-\nplete") == "incomplete"

    def test_rejoins_with_space_before_newline(self):
        assert fix_hyphenation("incom- \nplete") == "incomplete"

    def test_preserves_normal_hyphens(self):
        assert fix_hyphenation("well-known") == "well-known"

    def test_no_hyphenation_returns_unchanged(self):
        assert fix_hyphenation("Hello world") == "Hello world"

    def test_empty_string(self):
        assert fix_hyphenation("") == ""

    def test_multiple_hyphenations(self):
        assert fix_hyphenation("un-\nbeliev-\nable") == "unbelievable"


class TestStripFormattingCodes:
    def test_removes_newline_code(self):
        assert strip_formatting_codes("Hello\\NWorld") == "Hello World"

    def test_removes_lowercase_n(self):
        assert strip_formatting_codes("Hello\\nWorld") == "Hello World"

    def test_removes_position_tag(self):
        assert strip_formatting_codes("{pos(100,200)}Hello") == "Hello"

    def test_removes_alignment_tag(self):
        assert strip_formatting_codes("{an8}Hello") == "Hello"

    def test_removes_multiple_codes(self):
        assert strip_formatting_codes("{pos(0,0)}Hello{an8}") == "Hello"

    def test_no_codes_returns_unchanged(self):
        assert strip_formatting_codes("Hello world") == "Hello world"

    def test_empty_string(self):
        assert strip_formatting_codes("") == ""


class TestRemoveLineBreaks:
    def test_removes_newlines(self):
        assert remove_line_breaks("Hello\nWorld") == "Hello World"

    def test_removes_carriage_returns(self):
        assert remove_line_breaks("Hello\r\nWorld") == "Hello World"

    def test_removes_multiple_newlines(self):
        assert remove_line_breaks("Line1\nLine2\nLine3") == "Line1 Line2 Line3"

    def test_no_newlines_returns_unchanged(self):
        assert remove_line_breaks("Hello World") == "Hello World"

    def test_empty_string(self):
        assert remove_line_breaks("") == ""


class TestNormalizeWhitespace:
    def test_collapses_multiple_spaces(self):
        assert normalize_whitespace("Hello   World") == "Hello World"

    def test_trims_leading_whitespace(self):
        assert normalize_whitespace("  Hello") == "Hello"

    def test_trims_trailing_whitespace(self):
        assert normalize_whitespace("Hello  ") == "Hello"

    def test_fixes_ellipsis_spacing(self):
        assert normalize_whitespace("Wait ...") == "Wait..."

    def test_fixes_ellipsis_in_middle(self):
        assert normalize_whitespace("Wait ... what?") == "Wait... what?"

    def test_complex_whitespace_cleanup(self):
        assert (
            normalize_whitespace("  Hello    world  ...  goodbye  ")
            == "Hello world... goodbye"
        )

    def test_empty_string(self):
        assert normalize_whitespace("") == ""


class TestCleanTextPipeline:
    def test_pipeline_order_applies_all_cleaners(self):
        text = "<i>Hello\\Nworld</i>\nNew line"
        result = clean_text(text)
        assert "<i>" not in result
        assert "</i>" not in result
        assert "\\N" not in result
        assert "\n" not in result
        assert "Hello world" in result

    def test_fixes_hyphenation_before_removing_newlines(self):
        text = "incom-\nplete"
        result = clean_text(text)
        assert result == "incomplete"

    def test_handles_complex_subtitle(self):
        text = '<font color="#FF0000">Hello</font>\\NWell...  done'
        result = clean_text(text)
        assert result == "Hello Well... done"

    def test_empty_string(self):
        assert clean_text("") == ""

    def test_already_clean_text(self):
        assert clean_text("Hello world") == "Hello world"
