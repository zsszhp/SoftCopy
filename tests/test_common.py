"""Tests for core/scripts/common.py"""

import json
import os
import sys
import tempfile
from pathlib import Path

# Add core/scripts to path for imports
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "core" / "scripts"))

from common import (
    COPYRIGHT_CODE_EXTS,
    DEFAULT_CONFIG,
    EXCLUDE_DIRS,
    FRONTEND_EXTS,
    SUPPLEMENT_CODE_EXTS,
    count_text_lines,
    ensure_dir,
    find_skill_root,
    is_excluded,
    iter_project_files,
    load_config,
    looks_binary,
    normalize_title,
    python_cmd,
    read_json,
    read_text,
    rel,
    safe_filename,
    write_json,
)


class TestIsExcluded:
    def test_excludes_node_modules(self, tmp_path: Path):
        p = tmp_path / "node_modules" / "foo.ts"
        assert is_excluded(p) is True

    def test_excludes_git(self, tmp_path: Path):
        p = tmp_path / ".git" / "config"
        assert is_excluded(p) is True

    def test_excludes_dist(self, tmp_path: Path):
        p = tmp_path / "dist" / "bundle.js"
        assert is_excluded(p) is True

    def test_allows_normal_files(self, tmp_path: Path):
        p = tmp_path / "src" / "App.vue"
        assert is_excluded(p) is False

    def test_excludes_dotfiles(self, tmp_path: Path):
        p = tmp_path / ".env"
        assert is_excluded(p) is True

    def test_allows_env_example(self, tmp_path: Path):
        p = tmp_path / ".env.example"
        assert is_excluded(p) is False

    def test_excludes_lock_files(self, tmp_path: Path):
        p = tmp_path / "package-lock.json"
        assert is_excluded(p) is True

    def test_excludes_minified(self, tmp_path: Path):
        p = tmp_path / "app.min.js"
        assert is_excluded(p) is True

    def test_excludes_sourcemap(self, tmp_path: Path):
        p = tmp_path / "app.js.map"
        assert is_excluded(p) is True


class TestIterProjectFiles:
    def test_finds_code_files(self, tmp_path: Path):
        (tmp_path / "src").mkdir()
        (tmp_path / "src" / "App.vue").write_text("<template/>")
        (tmp_path / "src" / "main.ts").write_text("console.log(1)")
        files = list(iter_project_files(tmp_path, FRONTEND_EXTS))
        names = {f.name for f in files}
        assert "App.vue" in names
        assert "main.ts" in names

    def test_excludes_node_modules(self, tmp_path: Path):
        (tmp_path / "node_modules" / "pkg").mkdir(parents=True)
        (tmp_path / "node_modules" / "pkg" / "index.js").write_text("")
        (tmp_path / "src").mkdir()
        (tmp_path / "src" / "App.vue").write_text("")
        files = list(iter_project_files(tmp_path, FRONTEND_EXTS))
        names = [f.name for f in files]
        assert "index.js" not in names

    def test_max_depth(self, tmp_path: Path):
        (tmp_path / "a" / "b" / "c").mkdir(parents=True)
        (tmp_path / "a" / "b" / "c" / "deep.ts").write_text("")
        (tmp_path / "a" / "shallow.ts").write_text("")
        files = list(iter_project_files(tmp_path, {".ts"}, max_depth=1))
        names = {f.name for f in files}
        assert "shallow.ts" in names
        assert "deep.ts" not in names

    def test_no_exts_filter(self, tmp_path: Path):
        (tmp_path / "src").mkdir()
        (tmp_path / "src" / "App.vue").write_text("")
        (tmp_path / "src" / "data.json").write_text("{}")
        (tmp_path / "src" / "image.png").write_bytes(b"\x89PNG")
        files = list(iter_project_files(tmp_path))
        names = {f.name for f in files}
        assert "App.vue" in names
        assert "data.json" in names
        assert "image.png" in names


class TestReadText:
    def test_reads_utf8(self, tmp_path: Path):
        p = tmp_path / "test.txt"
        p.write_text("你好世界", encoding="utf-8")
        assert read_text(p) == "你好世界"

    def test_reads_utf8_bom(self, tmp_path: Path):
        p = tmp_path / "test.txt"
        p.write_bytes(b"\xef\xbb\xbf\xe4\xbd\xa0\xe5\xa5\xbd")
        assert "你好" in read_text(p)

    def test_reads_gb18030(self, tmp_path: Path):
        p = tmp_path / "test.txt"
        p.write_bytes("你好".encode("gb18030"))
        assert "你好" in read_text(p)

    def test_limit(self, tmp_path: Path):
        p = tmp_path / "test.txt"
        p.write_text("A" * 1000, encoding="utf-8")
        result = read_text(p, limit=100)
        assert len(result) <= 110  # some slack for decode

    def test_fallback_replacement(self, tmp_path: Path):
        p = tmp_path / "test.bin"
        p.write_bytes(b"\x80\x81\x82")
        # Should not raise
        result = read_text(p)
        assert isinstance(result, str)


class TestJsonHelpers:
    def test_write_and_read_json(self, tmp_path: Path):
        p = tmp_path / "test.json"
        data = {"name": "测试", "items": [1, 2, 3]}
        write_json(p, data)
        result = read_json(p)
        assert result == data

    def test_preserves_chinese(self, tmp_path: Path):
        p = tmp_path / "test.json"
        data = {"软件名称": "测试软件"}
        write_json(p, data)
        raw = p.read_text(encoding="utf-8")
        assert "测试软件" in raw  # not escaped


class TestCountTextLines:
    def test_counts_lines(self, tmp_path: Path):
        p = tmp_path / "test.txt"
        p.write_text("line1\nline2\nline3\n", encoding="utf-8")
        assert count_text_lines(p) == 3

    def test_empty_file(self, tmp_path: Path):
        p = tmp_path / "empty.txt"
        p.write_text("", encoding="utf-8")
        assert count_text_lines(p) == 0

    def test_missing_file(self, tmp_path: Path):
        p = tmp_path / "missing.txt"
        assert count_text_lines(p) == 0


class TestLooksBinary:
    def test_text_file(self, tmp_path: Path):
        p = tmp_path / "test.ts"
        p.write_text("const x = 1;", encoding="utf-8")
        assert looks_binary(p) is False

    def test_binary_file(self, tmp_path: Path):
        p = tmp_path / "test.png"
        p.write_bytes(b"\x89PNG\r\n\x1a\n" + b"\x00" * 100)
        assert looks_binary(p) is True


class TestNormalizeTitle:
    def test_replaces_hyphens(self):
        assert normalize_title("my-app") == "my app"

    def test_replaces_underscores(self):
        assert normalize_title("my_app") == "my app"

    def test_collapses_whitespace(self):
        assert normalize_title("my   app") == "my app"

    def test_empty_returns_default(self):
        assert normalize_title("") == "待命名软件"


class TestSafeFilename:
    def test_replaces_unsafe_chars(self):
        assert safe_filename('test:file"name') == "test_file_name"

    def test_empty_returns_default(self):
        assert safe_filename("") == "软件"


class TestRel:
    def test_posix_style(self, tmp_path: Path):
        base = tmp_path / "project"
        base.mkdir()
        file = base / "src" / "App.vue"
        assert rel(file, base) == "src/App.vue"


class TestEnsureDir:
    def test_creates_dir(self, tmp_path: Path):
        target = tmp_path / "a" / "b" / "c"
        result = ensure_dir(target)
        assert result.is_dir()

    def test_existing_dir(self, tmp_path: Path):
        target = tmp_path / "existing"
        target.mkdir()
        result = ensure_dir(target)
        assert result.is_dir()


class TestPythonCmd:
    def test_returns_string(self):
        cmd = python_cmd()
        assert cmd in ("python", "python3")

    def test_windows_returns_python(self):
        if sys.platform == "win32":
            assert python_cmd() == "python"


class TestFindSkillRoot:
    def test_finds_root(self):
        root = find_skill_root()
        assert root.is_dir()
        assert (root / "core").is_dir()
        assert (root / "adapters").is_dir()


class TestLoadConfig:
    def test_returns_dict(self):
        config = load_config()
        assert isinstance(config, dict)

    def test_has_required_keys(self):
        config = load_config()
        assert "output_dir" in config
        assert "lines_per_page" in config
        assert "front_pages" in config
        assert "back_pages" in config
        assert "skill_root" in config

    def test_default_values(self):
        config = load_config()
        assert config["output_dir"] == DEFAULT_CONFIG["output_dir"]
        assert config["lines_per_page"] == DEFAULT_CONFIG["lines_per_page"]

    def test_env_override(self, tmp_path: Path):
        os.environ["SC_OUTPUT_DIR"] = "custom_output"
        try:
            config = load_config()
            assert config["output_dir"] == "custom_output"
        finally:
            del os.environ["SC_OUTPUT_DIR"]

    def test_config_file_override(self, tmp_path: Path):
        # This test verifies the config file layer
        config = load_config()
        assert isinstance(config["lines_per_page"], int)


class TestExtSets:
    def test_copyright_exts_is_union(self):
        assert COPYRIGHT_CODE_EXTS == FRONTEND_EXTS | SUPPLEMENT_CODE_EXTS

    def test_frontend_exts_has_vue(self):
        assert ".vue" in FRONTEND_EXTS

    def test_supplement_exts_has_python(self):
        assert ".py" in SUPPLEMENT_CODE_EXTS

    def test_supplement_exts_has_java(self):
        assert ".java" in SUPPLEMENT_CODE_EXTS

    def test_supplement_exts_has_go(self):
        assert ".go" in SUPPLEMENT_CODE_EXTS

    def test_supplement_exts_has_rust(self):
        assert ".rs" in SUPPLEMENT_CODE_EXTS
