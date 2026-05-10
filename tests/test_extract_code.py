"""Tests for core/scripts/extract_code_material.py"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "core" / "scripts"))

from extract_code_material import (
    category_weight,
    normalize_line_range,
    paginate,
    should_skip_file,
)


class TestCategoryWeight:
    def test_entry_has_lowest_priority(self, tmp_path: Path):
        p = tmp_path / "src" / "main.ts"
        priority, _ = category_weight(p, tmp_path)
        assert priority == 0

    def test_route_has_low_priority(self, tmp_path: Path):
        p = tmp_path / "src" / "router" / "index.ts"
        priority, _ = category_weight(p, tmp_path)
        assert priority == 10

    def test_page_has_medium_priority(self, tmp_path: Path):
        p = tmp_path / "src" / "pages" / "Home.vue"
        priority, _ = category_weight(p, tmp_path)
        assert priority == 20

    def test_component_has_medium_priority(self, tmp_path: Path):
        p = tmp_path / "src" / "components" / "Button.vue"
        priority, _ = category_weight(p, tmp_path)
        assert priority == 50

    def test_style_has_high_priority(self, tmp_path: Path):
        p = tmp_path / "src" / "styles" / "main.css"
        priority, _ = category_weight(p, tmp_path)
        assert priority == 90


class TestShouldSkipFile:
    def test_skips_non_code_ext(self, tmp_path: Path):
        p = tmp_path / "image.png"
        p.write_bytes(b"\x89PNG")
        assert should_skip_file(p) is True

    def test_skips_binary_file(self, tmp_path: Path):
        p = tmp_path / "data.ts"
        p.write_bytes(b"\x00\x01\x02\x03")
        assert should_skip_file(p) is True

    def test_skips_empty_file(self, tmp_path: Path):
        p = tmp_path / "empty.ts"
        p.write_text("", encoding="utf-8")
        assert should_skip_file(p) is True

    def test_allows_normal_code(self, tmp_path: Path):
        p = tmp_path / "app.ts"
        p.write_text("const x = 1;", encoding="utf-8")
        assert should_skip_file(p) is False

    def test_skips_very_large_file(self, tmp_path: Path):
        p = tmp_path / "huge.ts"
        p.write_text("x\n" * 500_000, encoding="utf-8")
        assert p.stat().st_size > 800_000
        assert should_skip_file(p) is True


class TestPaginate:
    def test_exact_pages(self):
        lines = ["line"] * 180  # 180 / 60 = 3 pages
        pages = paginate(lines, 60)
        assert len(pages) == 3
        assert all(len(page) == 60 for page in pages)

    def test_partial_last_page(self):
        lines = ["line"] * 70  # 60 + 10
        pages = paginate(lines, 60)
        assert len(pages) == 2
        assert len(pages[0]) == 60
        assert len(pages[1]) == 10

    def test_empty_input(self):
        pages = paginate([], 60)
        assert len(pages) == 0

    def test_single_page(self):
        lines = ["line"] * 30
        pages = paginate(lines, 60)
        assert len(pages) == 1
        assert len(pages[0]) == 30


class TestNormalizeLineRange:
    def test_defaults(self):
        start, end = normalize_line_range(None, None, 100)
        assert start == 1
        assert end == 100

    def test_specified_range(self):
        start, end = normalize_line_range(10, 50, 100)
        assert start == 10
        assert end == 50

    def test_clamps_start(self):
        start, end = normalize_line_range(0, 50, 100)
        assert start == 1

    def test_clamps_end(self):
        start, end = normalize_line_range(1, 200, 100)
        assert end == 100

    def test_invalid_types(self):
        start, end = normalize_line_range("abc", "xyz", 100)
        assert start == 1
        assert end == 100
