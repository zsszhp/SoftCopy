"""Tests for core/scripts/build_docx_from_md.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "core" / "scripts"))

from build_docx_from_md import (
    DOCX_AVAILABLE,
    parse_application_field,
    parse_application_lines,
    parse_code_pages,
    strip_markdown_links,
)


class TestParseCodePages:
    def test_parses_pages(self, tmp_path: Path):
        md = tmp_path / "code.md"
        md.write_text(
            "# 代码材料（前30页）\n\n"
            "## 第 1 页\n\n```text\nline1\nline2\n```\n\n"
            "## 第 2 页\n\n```text\nline3\nline4\n```\n",
            encoding="utf-8",
        )
        pages = parse_code_pages(md)
        assert len(pages) == 2
        assert pages[0][0] == 1
        assert "line1" in pages[0][1]
        assert pages[1][0] == 2
        assert "line3" in pages[1][1]

    def test_empty_file(self, tmp_path: Path):
        md = tmp_path / "empty.md"
        md.write_text("# No pages here\n", encoding="utf-8")
        pages = parse_code_pages(md)
        assert len(pages) == 0


class TestParseApplicationField:
    def test_extracts_field(self, tmp_path: Path):
        md = tmp_path / "申请表信息.md"
        md.write_text(
            "# 申请表信息\n\n"
            "➤软件全称：测试软件\n"
            "➤版本号：V1.0\n"
            "➤著作权人：待用户确认\n",
            encoding="utf-8",
        )
        name = parse_application_field(md, "软件全称")
        assert name == "测试软件"

        version = parse_application_field(md, "版本号")
        assert version == "V1.0"

    def test_missing_field(self, tmp_path: Path):
        md = tmp_path / "申请表信息.md"
        md.write_text("# 申请表信息\n", encoding="utf-8")
        result = parse_application_field(md, "软件全称")
        assert result == ""

    def test_missing_file(self, tmp_path: Path):
        md = tmp_path / "nonexistent.md"
        result = parse_application_field(md, "软件全称")
        assert result == ""


class TestParseApplicationLines:
    def test_extracts_fields(self, tmp_path: Path):
        md = tmp_path / "申请表信息.md"
        md.write_text(
            "➤软件全称：测试软件\n"
            "➤著作权人：待用户确认\n",
            encoding="utf-8",
        )
        fields, warnings = parse_application_lines(md)
        assert len(fields) == 2
        assert len(warnings) == 1  # "待用户确认"

    def test_no_warnings(self, tmp_path: Path):
        md = tmp_path / "申请表信息.md"
        md.write_text("➤软件全称：测试软件\n", encoding="utf-8")
        fields, warnings = parse_application_lines(md)
        assert len(warnings) == 0


class TestStripMarkdownLinks:
    def test_strips_inline_link(self):
        result = strip_markdown_links("[text](http://example.com)")
        assert result == "text"
        assert "http" not in result

    def test_strips_autolink(self):
        result = strip_markdown_links("<http://example.com>")
        assert "example.com" in result

    def test_preserves_plain_text(self):
        result = strip_markdown_links("hello world")
        assert result == "hello world"


class TestDocxAvailable:
    def test_is_boolean(self):
        assert isinstance(DOCX_AVAILABLE, bool)
