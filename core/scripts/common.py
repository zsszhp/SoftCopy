#!/usr/bin/env python3
"""Shared helpers for the software copyright materials generator.

This module provides constants, path helpers, and utility functions used by
all workflow scripts. It is platform-independent and does not rely on any
specific AI coding assistant runtime.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Iterable

# ---------------------------------------------------------------------------
# Directory / file exclusion rules
# ---------------------------------------------------------------------------

EXCLUDE_DIRS: set[str] = {
    ".git",
    ".hg",
    ".svn",
    ".idea",
    ".vscode",
    "__pycache__",
    ".pytest_cache",
    "node_modules",
    "dist",
    "build",
    ".next",
    ".nuxt",
    ".output",
    "coverage",
    "target",
    "vendor",
    ".venv",
    "venv",
    "env",
    ".tox",
    ".mypy_cache",
    ".ruff_cache",
    "软件著作权申请资料",
    "software-copyright-materials",
    "software-copyright",
}

# ---------------------------------------------------------------------------
# File extension sets
# ---------------------------------------------------------------------------

CODE_EXTS: set[str] = {
    ".vue",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".mjs",
    ".cjs",
    ".css",
    ".scss",
    ".sass",
    ".less",
    ".html",
    ".svelte",
    ".astro",
    ".json",
    ".md",
}

FRONTEND_EXTS: set[str] = {
    ".vue",
    ".ts",
    ".tsx",
    ".js",
    ".jsx",
    ".mjs",
    ".css",
    ".scss",
    ".sass",
    ".less",
    ".html",
    ".svelte",
    ".astro",
}

SUPPLEMENT_CODE_EXTS: set[str] = {
    ".py",
    ".java",
    ".go",
    ".rs",
    ".cs",
    ".php",
    ".rb",
    ".kt",
    ".swift",
    ".sql",
    ".sh",
    ".toml",
    ".yml",
    ".yaml",
    ".json",
    ".c",
    ".cpp",
    ".h",
    ".hpp",
    ".dart",
    ".lua",
    ".r",
    ".scala",
    ".clj",
    ".ex",
    ".exs",
    ".erl",
    ".hs",
    ".zig",
    ".nim",
}

COPYRIGHT_CODE_EXTS: set[str] = FRONTEND_EXTS | SUPPLEMENT_CODE_EXTS

LOCK_FILES: set[str] = {
    "package-lock.json",
    "pnpm-lock.yaml",
    "yarn.lock",
    "bun.lockb",
    "bun.lock",
    "Gemfile.lock",
    "Cargo.lock",
    "poetry.lock",
    "uv.lock",
    "go.sum",
}

# ---------------------------------------------------------------------------
# Default configuration
# ---------------------------------------------------------------------------

DEFAULT_CONFIG: dict[str, Any] = {
    "output_dir": "软件著作权申请资料",
    "lines_per_page": 60,
    "front_pages": 30,
    "back_pages": 30,
    "manual_self_check_rounds": 3,
}

# ---------------------------------------------------------------------------
# Path helpers
# ---------------------------------------------------------------------------


def find_skill_root() -> Path:
    """Auto-detect the project root directory containing ``core/``.

    Walks upward from the script's location until it finds a directory that
    contains a ``core/`` subdirectory.  Falls back to a relative-path guess.
    """
    current = Path(__file__).resolve().parent
    for _ in range(10):  # safety bound
        if (current / "core").is_dir():
            return current
        parent = current.parent
        if parent == current:
            break
        current = parent
    # Fallback: assume scripts are at <root>/core/scripts/
    return Path(__file__).resolve().parent.parent


def python_cmd() -> str:
    """Return the best available Python command name.

    On Windows ``python3`` may not exist, while on Unix ``python`` may point
    to Python 2.  This helper picks the right one.
    """
    if sys.platform == "win32":
        return "python"
    return "python3"


def scripts_dir() -> Path:
    """Return the absolute path to ``core/scripts/``."""
    return find_skill_root() / "core" / "scripts"


def references_dir() -> Path:
    """Return the absolute path to ``core/references/``."""
    return find_skill_root() / "core" / "references"


def vendor_dir() -> Path:
    """Return the absolute path to ``core/vendor/``."""
    return find_skill_root() / "core" / "vendor"


# ---------------------------------------------------------------------------
# Configuration loader
# ---------------------------------------------------------------------------


def load_config() -> dict[str, Any]:
    """Load configuration from environment variables and optional config file.

    Priority (highest to lowest):
    1. Environment variables (``SC_`` prefix, e.g. ``SC_OUTPUT_DIR``)
    2. Config file at ``<skill_root>/config.json``
    3. Built-in defaults (``DEFAULT_CONFIG``)
    """
    config = dict(DEFAULT_CONFIG)
    root = find_skill_root()

    # Layer 2: config file
    config_file = root / "config.json"
    if config_file.exists():
        try:
            file_config = json.loads(config_file.read_text(encoding="utf-8"))
            if isinstance(file_config, dict):
                config.update(file_config)
        except (json.JSONDecodeError, OSError):
            pass

    # Layer 1: environment variables (highest priority)
    env_map = {
        "SC_OUTPUT_DIR": ("output_dir", str),
        "SC_LINES_PER_PAGE": ("lines_per_page", int),
        "SC_FRONT_PAGES": ("front_pages", int),
        "SC_BACK_PAGES": ("back_pages", int),
        "SC_MANUAL_SELF_CHECK_ROUNDS": ("manual_self_check_rounds", int),
        "SC_SKILL_ROOT": ("skill_root", str),
    }
    for env_key, (cfg_key, type_fn) in env_map.items():
        value = os.environ.get(env_key)
        if value is not None:
            try:
                config[cfg_key] = type_fn(value)
            except (ValueError, TypeError):
                pass

    config["skill_root"] = str(root)
    return config


# ---------------------------------------------------------------------------
# File filtering
# ---------------------------------------------------------------------------


def is_excluded(path: Path) -> bool:
    """Return True if *path* should be skipped during project traversal."""
    parts = set(path.parts)
    if parts & EXCLUDE_DIRS:
        return True
    name = path.name
    if name.startswith(".") and name not in {".env.example", ".env.local.example"}:
        return True
    if name in LOCK_FILES:
        return True
    if name.endswith(".map") or name.endswith(".min.js") or name.endswith(".min.css"):
        return True
    return False


def iter_project_files(
    project: Path,
    exts: set[str] | None = None,
    *,
    max_depth: int | None = None,
) -> Iterable[Path]:
    """Yield non-excluded files under *project*, optionally filtered by extension.

    Args:
        project: Root directory to walk.
        exts: If provided, only yield files whose suffix is in this set.
        max_depth: If provided, limit traversal depth (0 = root only).
    """
    project = project.resolve()
    for root, dirs, files in os.walk(project):
        root_path = Path(root)
        # Depth limit
        if max_depth is not None:
            depth = len(root_path.relative_to(project).parts)
            if depth > max_depth:
                dirs.clear()
                continue
        dirs[:] = sorted(d for d in dirs if not is_excluded(root_path / d))
        for filename in sorted(files):
            path = root_path / filename
            if is_excluded(path):
                continue
            if exts is not None and path.suffix.lower() not in exts:
                continue
            yield path


# ---------------------------------------------------------------------------
# Text / JSON helpers
# ---------------------------------------------------------------------------


def rel(path: Path, root: Path) -> str:
    """Return POSIX-style relative path string of *path* from *root*."""
    return path.resolve().relative_to(root.resolve()).as_posix()


def read_text(path: Path, limit: int | None = None) -> str:
    """Read text from *path*, trying multiple encodings.

    Tries UTF-8, UTF-8-BOM, GB18030, Latin-1 in order.
    Falls back to UTF-8 with replacement characters.
    """
    data = path.read_bytes()
    if limit is not None:
        data = data[:limit]
    for encoding in ("utf-8", "utf-8-sig", "gb18030", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="replace")


def read_json(path: Path) -> dict[str, Any]:
    """Read and parse a JSON file."""
    return json.loads(read_text(path))


def write_json(path: Path, data: Any) -> None:
    """Write *data* as pretty-printed JSON (UTF-8, no ASCII escaping)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def count_text_lines(path: Path) -> int:
    """Return the number of text lines in *path*, or 0 on error."""
    try:
        text = read_text(path)
    except Exception:
        return 0
    if not text:
        return 0
    return len(text.splitlines())


# ---------------------------------------------------------------------------
# File type detection
# ---------------------------------------------------------------------------


def looks_binary(path: Path) -> bool:
    """Return True if *path* appears to be a binary file."""
    try:
        chunk = path.read_bytes()[:4096]
    except Exception:
        return True
    return b"\x00" in chunk


# ---------------------------------------------------------------------------
# String helpers
# ---------------------------------------------------------------------------


def normalize_title(value: str) -> str:
    """Replace hyphens/underscores with spaces and collapse whitespace."""
    value = re.sub(r"[-_]+", " ", value).strip()
    value = re.sub(r"\s+", " ", value)
    return value or "待命名软件"


def safe_filename(value: str) -> str:
    """Replace filesystem-unsafe characters with underscores."""
    value = re.sub(r'[\\/:*?"<>|]+', "_", value).strip()
    return value or "软件"


# ---------------------------------------------------------------------------
# Directory helpers
# ---------------------------------------------------------------------------


def ensure_dir(path: Path) -> Path:
    """Create *path* (with parents) if it doesn't exist, then return it."""
    path.mkdir(parents=True, exist_ok=True)
    return path
