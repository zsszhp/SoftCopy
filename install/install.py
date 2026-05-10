#!/usr/bin/env python3
"""Cross-platform installer for software-copyright skill.

Automatically detects the current AI coding assistant platform and deploys
the appropriate adapter. Supports Codex, Claude Code, Comate, Trae,
CodeBuddy, Qoder, MarsCode, Cursor, Windsurf, CodeGeeX, Kwaipilot, and Augment.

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
    # --- 原有 4 个平台 ---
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
        "display": "Comate (百度)",
        "adapter_dir": "comate",
        "target_path": ".comate/skills/software-copyright",
        "description": "Install to .comate/skills/software-copyright/ in current project",
    },
    "trae": {
        "display": "Trae (字节跳动)",
        "adapter_dir": "trae",
        "target_path": ".trae/skills/software-copyright",
        "description": "Install to .trae/skills/software-copyright/ in current project",
    },
    # --- 新增国内 AI 编程助手平台 ---
    "codebuddy": {
        "display": "CodeBuddy (腾讯)",
        "adapter_dir": "codebuddy",
        "target_path": "~/.codebuddy/skills/software-copyright",
        "description": "Install to ~/.codebuddy/skills/software-copyright/ (user-level) "
                       "or .codebuddy/skills/software-copyright/ (project-level)",
    },
    "qoder": {
        "display": "Qoder / 通义灵码 (阿里)",
        "adapter_dir": "qoder",
        "target_path": ".agents/skills/software-copyright",
        "description": "Install to .agents/skills/software-copyright/ in current project "
                       "(also compatible with AGENTS.md)",
    },
    "marscode": {
        "display": "MarsCode / 豆包 (字节跳动)",
        "adapter_dir": "marscode",
        "target_path": ".marscode/skills/software-copyright",
        "description": "Install to .marscode/skills/software-copyright/ in current project",
    },
    # --- 新增国际 AI 编程助手平台 ---
    "cursor": {
        "display": "Cursor (Cursor Inc.)",
        "adapter_dir": "cursor",
        "target_path": ".cursor/skills/software-copyright",
        "description": "Install to .cursor/skills/software-copyright/ in current project",
    },
    "windsurf": {
        "display": "Windsurf (Codeium)",
        "adapter_dir": "windsurf",
        "target_path": "~/.codeium/windsurf/skills/software-copyright",
        "description": "Install to ~/.codeium/windsurf/skills/software-copyright/ (user-level) "
                       "or .windsurf/skills/software-copyright/ (project-level)",
    },
    "codegeex": {
        "display": "CodeGeeX (智谱 AI)",
        "adapter_dir": "agents-skills",
        "target_path": ".agents/skills/software-copyright",
        "description": "Install to .agents/skills/software-copyright/ in current project "
                       "(Agent Skills open standard)",
    },
    "kwaipilot": {
        "display": "Kwaipilot (快手)",
        "adapter_dir": "agents-skills",
        "target_path": ".agents/skills/software-copyright",
        "description": "Install to .agents/skills/software-copyright/ in current project "
                       "(Agent Skills open standard)",
    },
    "augment": {
        "display": "Augment (Augment Code)",
        "adapter_dir": "augment",
        "target_path": ".augment/skills/software-copyright",
        "description": "Install to .augment/skills/software-copyright/ in current project",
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
    """Auto-detect the current AI coding platform based on environment.

    检测顺序：
    1. Codex -- 用户级 ~/.codex/ 目录
    2. Claude Code -- 用户级 ~/.claude/ 目录
    3. CodeBuddy -- 用户级 ~/.codebuddy/ 目录
    4. Windsurf -- 用户级 ~/.codeium/windsurf/ 目录
    5. Comate -- 项目级 .comate/ 目录
    6. Trae -- 项目级 .trae/ 目录
    7. Qoder / CodeGeeX / Kwaipilot -- 项目级 .agents/ 目录
    8. MarsCode -- 项目级 .marscode/ 目录
    9. Cursor -- 项目级 .cursor/ 目录
    10. Augment -- 项目级 .augment/ 目录
    """
    home = Path.home()
    cwd = Path.cwd()

    # 用户级检测（优先级从高到低）
    if (home / ".codex").exists() or (home / ".codex" / "skills").is_dir():
        return "codex"

    if (home / ".claude").exists() or (home / ".claude" / "CLAUDE.md").exists():
        return "claude-code"

    if (home / ".codebuddy").exists() or (home / ".codebuddy" / "skills").is_dir():
        return "codebuddy"

    if (home / ".codeium" / "windsurf").exists() or (home / ".codeium" / "windsurf" / "skills").is_dir():
        return "windsurf"

    # 项目级检测（优先级从高到低）
    if cwd.joinpath(".comate").exists():
        return "comate"

    if cwd.joinpath(".trae").exists():
        return "trae"

    if cwd.joinpath(".agents").exists() or cwd.joinpath(".agents" / "skills").is_dir():
        # .agents/skills/ 被 Qoder、CodeGeeX、Kwaipilot 共用
        # 优先返回 qoder（阿里通义灵码），用户可通过 --platform 指定其他平台
        return "qoder"

    if cwd.joinpath(".marscode").exists():
        return "marscode"

    if cwd.joinpath(".cursor").exists():
        return "cursor"

    if cwd.joinpath(".augment").exists():
        return "augment"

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
    """Install the Codex adapter.

    Codex 使用用户级目录 ~/.codex/skills/，安装时复制 core/ 和适配器文件。
    """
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
    """Install the Claude Code adapter by appending to CLAUDE.md.

    Claude Code 不使用 skills 目录，而是将适配器内容追加到项目或用户级 CLAUDE.md。
    """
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


def install_codebuddy(skill_root: Path) -> str:
    """Install the CodeBuddy adapter.

    CodeBuddy 支持用户级 ~/.codebuddy/skills/ 和项目级 .codebuddy/skills/。
    优先安装到用户级目录；如果用户级不可写则回退到项目级。
    """
    # 优先尝试用户级安装
    user_target = Path.home() / ".codebuddy" / "skills" / "software-copyright"
    try:
        user_target.mkdir(parents=True, exist_ok=True)
        copy_core(skill_root, user_target)
        adapter_src = skill_root / "adapters" / "codebuddy"
        for item in adapter_src.iterdir():
            if item.is_file():
                shutil.copy2(item, user_target / item.name)
        return str(user_target)
    except (PermissionError, OSError):
        # 用户级不可写，回退到项目级
        pass

    # 项目级安装
    project_target = Path.cwd() / ".codebuddy" / "skills" / "software-copyright"
    project_target.mkdir(parents=True, exist_ok=True)
    copy_core(skill_root, project_target)
    adapter_src = skill_root / "adapters" / "codebuddy"
    for item in adapter_src.iterdir():
        if item.is_file():
            shutil.copy2(item, project_target / item.name)
    return str(project_target)


def install_windsurf(skill_root: Path) -> str:
    """Install the Windsurf adapter.

    Windsurf 支持用户级 ~/.codeium/windsurf/skills/ 和项目级 .windsurf/skills/。
    优先安装到用户级目录；如果用户级不可写则回退到项目级。
    """
    # 优先尝试用户级安装
    user_target = Path.home() / ".codeium" / "windsurf" / "skills" / "software-copyright"
    try:
        user_target.mkdir(parents=True, exist_ok=True)
        copy_core(skill_root, user_target)
        adapter_src = skill_root / "adapters" / "windsurf"
        for item in adapter_src.iterdir():
            if item.is_file():
                shutil.copy2(item, user_target / item.name)
        return str(user_target)
    except (PermissionError, OSError):
        # 用户级不可写，回退到项目级
        pass

    # 项目级安装
    project_target = Path.cwd() / ".windsurf" / "skills" / "software-copyright"
    project_target.mkdir(parents=True, exist_ok=True)
    copy_core(skill_root, project_target)
    adapter_src = skill_root / "adapters" / "windsurf"
    for item in adapter_src.iterdir():
        if item.is_file():
            shutil.copy2(item, project_target / item.name)
    return str(project_target)


def install_project_level(skill_root: Path, platform: str) -> str:
    """Install a project-level adapter (Comate, Trae, Qoder, MarsCode, Cursor, etc.).

    通用项目级安装函数：将 core/ 目录和适配器文件复制到当前项目的 skills 目录下。
    适用于所有使用项目级 .<platform>/skills/ 目录结构的平台。
    """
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

    # 根据平台类型选择安装函数
    if platform == "codex":
        result = install_codex(skill_root)
    elif platform == "claude-code":
        result = install_claude_code(skill_root)
    elif platform == "codebuddy":
        result = install_codebuddy(skill_root)
    elif platform == "windsurf":
        result = install_windsurf(skill_root)
    else:
        result = install_project_level(skill_root, platform)

    print(f"\nInstallation complete: {result}")
    print(f"\nTo use: start a new session in your AI coding assistant")
    print(f"and ask to generate software copyright (软著) materials.")


if __name__ == "__main__":
    main()
