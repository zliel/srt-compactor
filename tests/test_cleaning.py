import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from srt_compactor import strip_html_tags, strip_non_speech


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


