#!/usr/bin/env python3
"""Cross-platform installer for software-copyright skill.

Automatically detects the current AI coding assistant platform and deploys
the appropriate adapter. Supports Codex, Claude Code, Comate, and Trae.

Usage:
    python install.py                  # Auto-detect platform
    python install.py --platform codex # Specify platform
    python install.py --list           # List supported platforms
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

# ---------------------------------------------------------------------------
# Platform definitions
# ---------------------------------------------------------------------------

PLATFORMS: dict[str, dict[str, str]] = {
    "codex": {
        "display": "Codex (OpenAI)",
        "adapter_dir": "codex",
        "target_path": "~/.codex/skills/software-copyright",
        "description": "Install to ~/.codex/skills/software-copyright/",
    },
    "claude-code": {
        "display": "Claude Code (Anthropic)",
        "adapter_dir": "claude-code",
        "target_path": None,  # Appends to CLAUDE.md
        "description": "Append instructions to project or user CLAUDE.md",
    },
    "comate": {
        "display": "Comate (Baidu)",
        "adapter_dir": "comate",
        "target_path": ".comate/skills/software-copyright",
        "description": "Install to .comate/skills/software-copyright/ in current project",
    },
    "trae": {
        "display": "Trae (ByteDance)",
        "adapter_dir": "trae",
        "target_path": ".trae/skills/software-copyright",
        "description": "Install to .trae/skills/software-copyright/ in current project",
    },
}


def find_skill_root() -> Path:
    """Find the project root directory."""
    # Try relative to this script
    script_dir = Path(__file__).resolve().parent
    candidate = script_dir.parent
    if (candidate / "core").is_dir() and (candidate / "adapters").is_dir():
        return candidate
    # Try current working directory
    cwd = Path.cwd()
    if (cwd / "core").is_dir() and (cwd / "adapters").is_dir():
        return cwd
    raise SystemExit(
        "Cannot find project root (expected core/ and adapters/ directories). "
        "Please run this script from the project root or install/ directory."
    )


# ---------------------------------------------------------------------------
# Platform detection
# ---------------------------------------------------------------------------


def detect_platform() -> str | None:
    """Auto-detect the current AI coding platform based on environment."""
    home = Path.home()

    # Check for Codex
    if (home / ".codex").exists() or (home / ".codex" / "skills").is_dir():
        return "codex"

    # Check for Claude Code
    if (home / ".claude").exists() or (home / ".claude" / "CLAUDE.md").exists():
        return "claude-code"

    # Check for Comate (project-level)
    if Path.cwd().joinpath(".comate").exists():
        return "comate"

    # Check for Trae (project-level)
    if Path.cwd().joinpath(".trae").exists():
        return "trae"

    return None


# ---------------------------------------------------------------------------
# Installation functions
# ---------------------------------------------------------------------------


def copy_core(skill_root: Path, target: Path) -> None:
    """Copy the core/ directory to the target."""
    core_src = skill_root / "core"
    core_dst = target / "core"
    if core_dst.exists():
        shutil.rmtree(core_dst)
    shutil.copytree(core_src, core_dst)


def install_codex(skill_root: Path) -> str:
    """Install the Codex adapter."""
    target = Path(PLATFORMS["codex"]["target_path"]).expanduser()
    target.mkdir(parents=True, exist_ok=True)

    # Copy core
    copy_core(skill_root, target)

    # Copy adapter files
    adapter_src = skill_root / "adapters" / "codex"
    for item in adapter_src.iterdir():
        if item.is_file():
            shutil.copy2(item, target / item.name)
        elif item.is_dir():
            dst_dir = target / item.name
            if dst_dir.exists():
                shutil.rmtree(dst_dir)
            shutil.copytree(item, dst_dir)

    return str(target)


def install_claude_code(skill_root: Path) -> str:
    """Install the Claude Code adapter by appending to CLAUDE.md."""
    claude_md_src = skill_root / "adapters" / "claude-code" / "CLAUDE.md"
    if not claude_md_src.exists():
        raise SystemExit(f"CLAUDE.md not found at {claude_md_src}")

    content = claude_md_src.read_text(encoding="utf-8")

    # Try project-level first
    project_claude = Path.cwd() / "CLAUDE.md"
    if project_claude.exists():
        existing = project_claude.read_text(encoding="utf-8")
        if "# Software Copyright Materials Generator" in existing:
            return f"Project CLAUDE.md already contains the skill: {project_claude}"
        with open(project_claude, "a", encoding="utf-8") as f:
            f.write("\n\n" + content)
        return f"Appended to project CLAUDE.md: {project_claude}"

    # Fall back to user-level
    user_claude = Path.home() / ".claude" / "CLAUDE.md"
    user_claude.parent.mkdir(parents=True, exist_ok=True)
    if user_claude.exists():
        existing = user_claude.read_text(encoding="utf-8")
        if "# Software Copyright Materials Generator" in existing:
            return f"User CLAUDE.md already contains the skill: {user_claude}"
        with open(user_claude, "a", encoding="utf-8") as f:
            f.write("\n\n" + content)
        return f"Appended to user CLAUDE.md: {user_claude}"

    # Create new user-level CLAUDE.md
    user_claude.write_text(content, encoding="utf-8")
    return f"Created user CLAUDE.md: {user_claude}"


def install_project_level(skill_root: Path, platform: str) -> str:
    """Install a project-level adapter (Comate or Trae)."""
    config = PLATFORMS[platform]
    target = Path.cwd() / config["target_path"]
    target.mkdir(parents=True, exist_ok=True)

    # Copy core
    copy_core(skill_root, target)

    # Copy adapter files
    adapter_src = skill_root / "adapters" / config["adapter_dir"]
    for item in adapter_src.iterdir():
        if item.is_file():
            shutil.copy2(item, target / item.name)

    return str(target)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Install software-copyright skill for your AI coding assistant"
    )
    parser.add_argument(
        "--platform",
        choices=list(PLATFORMS.keys()),
        help="Target platform (auto-detected if not specified)",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List supported platforms and exit",
    )
    args = parser.parse_args()

    if args.list:
        print("Supported platforms:\n")
        for key, config in PLATFORMS.items():
            print(f"  {key:15s} {config['display']}")
            print(f"  {'':15s} {config['description']}")
            print()
        return

    skill_root = find_skill_root()
    platform = args.platform or detect_platform()

    if platform is None:
        print("Could not auto-detect your AI coding platform.")
        print("\nPlease specify one with --platform:")
        for key, config in PLATFORMS.items():
            print(f"  {key:15s} {config['display']}")
        raise SystemExit(1)

    config = PLATFORMS[platform]
    print(f"Installing for {config['display']}...")

    if platform == "codex":
        result = install_codex(skill_root)
    elif platform == "claude-code":
        result = install_claude_code(skill_root)
    else:
        result = install_project_level(skill_root, platform)

    print(f"\nInstallation complete: {result}")
    print(f"\nTo use: start a new session in your AI coding assistant")
    print(f"and ask to generate software copyright (软著) materials.")


if __name__ == "__main__":
    main()
