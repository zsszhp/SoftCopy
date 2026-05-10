#!/usr/bin/env python3
"""Analyze a project and produce facts used by the copyright material workflow.

Supports Node.js (frontend/backend), Python, Go, Java, Rust, and other
project types.  Detects frameworks, languages, entry points, routes, pages,
components, and APIs.
"""

from __future__ import annotations

import argparse
import re
from collections import Counter
from pathlib import Path
from typing import Any

from common import (
    CODE_EXTS,
    COPYRIGHT_CODE_EXTS,
    FRONTEND_EXTS,
    SUPPLEMENT_CODE_EXTS,
    count_text_lines,
    iter_project_files,
    load_config,
    read_json,
    read_text,
    rel,
    write_json,
    normalize_title,
    python_cmd,
)

# ---------------------------------------------------------------------------
# Framework detection (npm dependencies -> framework labels)
# ---------------------------------------------------------------------------

DEPENDENCY_FRAMEWORKS: dict[str, str] = {
    "vue": "Vue",
    "@vue/runtime-core": "Vue",
    "react": "React",
    "next": "Next.js",
    "nuxt": "Nuxt",
    "svelte": "Svelte",
    "sveltekit": "SvelteKit",
    "astro": "Astro",
    "@angular/core": "Angular",
    "vite": "Vite",
    "uni-app": "UniApp",
    "@dcloudio/uni-app": "UniApp",
    "electron": "Electron",
    "@tauri-apps/api": "Tauri",
    "express": "Express",
    "fastify": "Fastify",
    "koa": "Koa",
    "nest": "NestJS",
    "@nestjs/core": "NestJS",
    "remix": "Remix",
    "gatsby": "Gatsby",
    "quasar": "Quasar",
    "vuetify": "Vuetify",
    "element-plus": "Element Plus",
    "ant-design-vue": "Ant Design Vue",
    "antd": "Ant Design",
    "@mui/material": "Material UI",
    "chakra-ui": "Chakra UI",
    "@chakra-ui/react": "Chakra UI",
}

# Python framework markers (in requirements.txt or pyproject.toml)
PYTHON_FRAMEWORK_MARKERS: dict[str, str] = {
    "django": "Django",
    "flask": "Flask",
    "fastapi": "FastAPI",
    "sanic": "Sanic",
    "tornado": "Tornado",
    "starlette": "Starlette",
    "celery": "Celery",
    "scrapy": "Scrapy",
    "sqlalchemy": "SQLAlchemy",
}

# Go framework markers (in go.mod)
GO_FRAMEWORK_MARKERS: dict[str, str] = {
    "gin-gonic/gin": "Gin",
    "labstack/echo": "Echo",
    "fiber": "Fiber",
    "gorilla/mux": "Gorilla Mux",
    "go-chi/chi": "Chi",
    "beego": "Beego",
}

ENTRY_NAMES: set[str] = {
    "main.ts",
    "main.js",
    "main.tsx",
    "main.jsx",
    "index.tsx",
    "index.jsx",
    "app.vue",
    "App.vue",
    "app.tsx",
    "main.py",
    "app.py",
    "manage.py",
    "main.go",
    "main.rs",
    "Main.java",
    "Application.java",
}


# ---------------------------------------------------------------------------
# Package / dependency loading
# ---------------------------------------------------------------------------


def load_package(project: Path) -> tuple[dict[str, Any] | None, Path | None]:
    """Find and parse the project's ``package.json``."""
    candidates = [
        project / "package.json",
        project / "frontend/package.json",
        project / "client/package.json",
        project / "web/package.json",
        project / "app/package.json",
    ]
    for package_path in candidates:
        if not package_path.exists():
            continue
        try:
            return read_json(package_path), package_path
        except Exception:
            continue
    return None, None


def load_python_deps(project: Path) -> dict[str, str]:
    """Read Python dependencies from requirements.txt or pyproject.toml."""
    deps: dict[str, str] = {}

    # requirements.txt
    req_file = project / "requirements.txt"
    if req_file.exists():
        try:
            for line in read_text(req_file).splitlines():
                line = line.strip()
                if line and not line.startswith("#") and not line.startswith("-"):
                    parts = re.split(r"[=<>~!]+", line, maxsplit=1)
                    deps[parts[0].strip().lower()] = parts[1].strip() if len(parts) > 1 else "*"
        except Exception:
            pass

    # pyproject.toml (basic parsing)
    pyproject = project / "pyproject.toml"
    if pyproject.exists():
        try:
            text = read_text(pyproject)
            # Find [project.dependencies] section
            in_deps = False
            for line in text.splitlines():
                stripped = line.strip()
                if stripped == "[project.dependencies]":
                    in_deps = True
                    continue
                if stripped.startswith("["):
                    in_deps = False
                    continue
                if in_deps and "=" in stripped:
                    name = stripped.split("=")[0].strip().lower()
                    deps[name] = "*"
        except Exception:
            pass

    return deps


def load_go_module(project: Path) -> dict[str, str]:
    """Read Go module dependencies from go.mod."""
    deps: dict[str, str] = {}
    go_mod = project / "go.mod"
    if not go_mod.exists():
        return deps
    try:
        text = read_text(go_mod)
        in_require = False
        for line in text.splitlines():
            stripped = line.strip()
            if stripped.startswith("require ("):
                in_require = True
                continue
            if stripped == ")":
                in_require = False
                continue
            if in_require or stripped.startswith("require "):
                parts = stripped.replace("require ", "").split()
                if len(parts) >= 2:
                    deps[parts[0]] = parts[1]
    except Exception:
        pass
    return deps


# ---------------------------------------------------------------------------
# Framework detection
# ---------------------------------------------------------------------------


def detect_frameworks(
    package: dict[str, Any] | None,
    python_deps: dict[str, str],
    go_deps: dict[str, str],
    files: list[Path],
    project: Path,
) -> list[str]:
    """Detect frameworks from all sources: npm, Python, Go, and file heuristics."""
    found: set[str] = set()

    # npm dependencies
    if package:
        deps: dict[str, Any] = {}
        for key in ("dependencies", "devDependencies", "peerDependencies"):
            deps.update(package.get(key) or {})
        for dep in deps:
            if dep in DEPENDENCY_FRAMEWORKS:
                found.add(DEPENDENCY_FRAMEWORKS[dep])

    # Python dependencies
    for dep_name in python_deps:
        if dep_name in PYTHON_FRAMEWORK_MARKERS:
            found.add(PYTHON_FRAMEWORK_MARKERS[dep_name])

    # Go dependencies
    for dep_path in go_deps:
        for marker, label in GO_FRAMEWORK_MARKERS.items():
            if marker in dep_path:
                found.add(label)

    # File suffix heuristics
    suffixes = {p.suffix.lower() for p in files}
    if ".vue" in suffixes:
        found.add("Vue")
    if ".tsx" in suffixes or ".jsx" in suffixes:
        if "Vue" not in found:
            found.add("React")

    # Config file heuristics
    config_files = {
        "vite.config.ts": "Vite",
        "vite.config.js": "Vite",
        "next.config.js": "Next.js",
        "next.config.ts": "Next.js",
        "next.config.mjs": "Next.js",
        "nuxt.config.ts": "Nuxt",
        "nuxt.config.js": "Nuxt",
        "svelte.config.js": "SvelteKit",
        "astro.config.mjs": "Astro",
        "angular.json": "Angular",
    }
    for cfg_name, framework in config_files.items():
        if (project / cfg_name).exists():
            found.add(framework)

    # Docker / CI detection
    if (project / "Dockerfile").exists() or (project / "docker-compose.yml").exists():
        found.add("Docker")
    if (project / ".github" / "workflows").is_dir():
        found.add("GitHub Actions")

    return sorted(found)


# ---------------------------------------------------------------------------
# File classification
# ---------------------------------------------------------------------------


def classify(path: Path, project: Path) -> str:
    """Assign a category string to a file based on its path and name."""
    r = rel(path, project).lower()
    name = path.name
    if (
        name in ENTRY_NAMES
        or r in {"src/app/page.tsx", "src/app/layout.tsx", "app/page.tsx", "app/layout.tsx"}
        or r.endswith("/src/app/page.tsx")
        or r.endswith("/src/app/layout.tsx")
    ):
        return "entry"
    if path.suffix.lower() in {".css", ".scss", ".sass", ".less"}:
        return "style"
    if any(part in r for part in ("/router/", "/routes/", "router.", "routes.")):
        return "route"
    if any(part in r for part in ("/pages/", "/views/", "/app/", "/screens/", "/templates/")):
        return "page"
    if "/components/" in r:
        return "component"
    if any(part in r for part in ("/api/", "/apis/", "/services/", "/controllers/", "request.", "/request/")):
        return "api"
    if any(part in r for part in ("/store/", "/stores/", "/pinia/", "/redux/", "/zustand/", "/models/")):
        return "state"
    if any(part in r for part in ("/utils/", "/lib/", "/hooks/", "/composables/", "/helpers/", "/common/")):
        return "utility"
    return "source"


# ---------------------------------------------------------------------------
# Route extraction
# ---------------------------------------------------------------------------


def extract_route_paths(path: Path) -> list[str]:
    """Extract route paths from a source file using regex."""
    try:
        text = read_text(path, limit=200_000)
    except Exception:
        return []
    patterns = [
        r"path\s*:\s*['\"]([^'\"]+)['\"]",
        r"<Route[^>]+path=['\"]([^'\"]+)['\"]",
        r"href=['\"](/[^'\"]*)['\"]",
    ]
    routes: list[str] = []
    for pattern in patterns:
        for match in re.findall(pattern, text):
            if match.startswith("/") and len(match) < 120 and "*" not in match:
                routes.append(match)
    return routes


# ---------------------------------------------------------------------------
# README summarization
# ---------------------------------------------------------------------------


def summarize_readme(project: Path) -> str:
    """Read up to 60 non-empty lines from the project README."""
    for name in ("README.md", "README.zh.md", "readme.md", "Readme.md", "README.rst"):
        path = project / name
        if path.exists():
            text = read_text(path, limit=4000)
            return "\n".join(line.strip() for line in text.splitlines()[:60] if line.strip())
    return ""


# ---------------------------------------------------------------------------
# Main analysis
# ---------------------------------------------------------------------------


def analyze(project: Path) -> dict[str, Any]:
    """Produce a comprehensive analysis of the project."""
    project = project.resolve()
    package, package_path = load_package(project)
    python_deps = load_python_deps(project)
    go_deps = load_go_module(project)

    all_code_files = list(iter_project_files(project, COPYRIGHT_CODE_EXTS))
    frontend_files = [p for p in all_code_files if p.suffix.lower() in FRONTEND_EXTS]
    backend_files = [p for p in all_code_files if p.suffix.lower() in SUPPLEMENT_CODE_EXTS]

    class_counts: Counter[str] = Counter()
    extension_counts: Counter[str] = Counter()
    source_lines = 0
    categorized: dict[str, list[str]] = {
        "entry": [],
        "route": [],
        "page": [],
        "component": [],
        "api": [],
        "state": [],
        "utility": [],
        "style": [],
        "source": [],
    }
    route_paths: list[str] = ["/"]

    for path in all_code_files:
        category = classify(path, project)
        class_counts[category] += 1
        extension_counts[path.suffix.lower()] += 1
        categorized[category].append(rel(path, project))
        source_lines += count_text_lines(path)
        if category in {"route", "page", "entry"}:
            route_paths.extend(extract_route_paths(path))

    # Package info
    package_name = ""
    scripts: dict[str, str] = {}
    dependencies: dict[str, str] = {}
    if package:
        package_name = str(package.get("name") or "")
        scripts = {k: str(v) for k, v in (package.get("scripts") or {}).items()}
        for key in ("dependencies", "devDependencies"):
            dependencies.update({k: str(v) for k, v in (package.get(key) or {}).items()})

    frameworks = detect_frameworks(package, python_deps, go_deps, all_code_files, project)
    language = infer_language(extension_counts, frameworks)
    route_paths = sorted(set(route_paths), key=lambda x: (x.count("/"), x))

    # Project type detection
    project_type = infer_project_type(package, python_deps, go_deps, extension_counts, project)

    return {
        "project_root": str(project),
        "project_name": project.name,
        "project_type": project_type,
        "software_name_candidate": normalize_title(package_name or project.name),
        "package": {
            "name": package_name,
            "path": rel(package_path, project) if package_path else "",
            "version": str(package.get("version") or "V1.0") if package else "V1.0",
            "scripts": scripts,
            "dependency_names": sorted(dependencies),
        },
        "python_dependencies": dict(sorted(python_deps.items())) if python_deps else {},
        "go_module_deps": dict(sorted(go_deps.items())) if go_deps else {},
        "frameworks": frameworks,
        "language": language,
        "source": {
            "file_count": len(all_code_files),
            "line_count": source_lines,
            "extension_counts": dict(sorted(extension_counts.items())),
            "category_counts": dict(sorted(class_counts.items())),
            "categorized_files": {k: v[:80] for k, v in categorized.items() if v},
        },
        "routes": route_paths[:80],
        "readme_excerpt": summarize_readme(project),
        "run_command_candidates": infer_run_commands(scripts, project_type),
        "feature_candidates": infer_features(categorized, route_paths),
        "has_docker": (project / "Dockerfile").exists() or (project / "docker-compose.yml").exists(),
        "has_ci": (project / ".github" / "workflows").is_dir() or (project / ".gitlab-ci.yml").exists(),
    }


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def infer_project_type(
    package: dict[str, Any] | None,
    python_deps: dict[str, str],
    go_deps: dict[str, str],
    extension_counts: Counter[str],
    project: Path,
) -> str:
    """Determine the project type string."""
    types: list[str] = []
    if package:
        types.append("Node.js")
    if python_deps:
        types.append("Python")
    if go_deps or (project / "go.mod").exists():
        types.append("Go")
    if (project / "Cargo.toml").exists():
        types.append("Rust")
    if (project / "pom.xml").exists() or (project / "build.gradle").exists() or (project / "build.gradle.kts").exists():
        types.append("Java")
    if not types:
        # Fall back to extension heuristics
        if extension_counts.get(".py"):
            types.append("Python")
        elif extension_counts.get(".java"):
            types.append("Java")
        elif extension_counts.get(".go"):
            types.append("Go")
        elif extension_counts.get(".rs"):
            types.append("Rust")
        else:
            types.append("Unknown")
    return "/".join(types)


def infer_workdir(out: Path) -> Path:
    """Determine the workflow output directory from the output file path."""
    if out.parent.name == "analysis":
        return out.parent.parent
    return out.parent


def check_environment_gate(out: Path) -> None:
    """Stop execution if the environment gate has not been passed."""
    workdir = infer_workdir(out)
    env_path = workdir / "环境检查.json"
    if not env_path.exists():
        return
    env = read_json(env_path)
    if not env.get("requires_user_input"):
        return
    confirmation_path = workdir / "环境确认.json"
    confirmed = False
    if confirmation_path.exists():
        confirmed = bool(read_json(confirmation_path).get("environment_confirmed"))
    if not confirmed:
        raise SystemExit(
            "STOP_FOR_USER\n"
            "NEXT_ACTION: 完整 DOCX 环境未确认。请先让用户选择安装完整环境或使用基础 DOCX 兜底继续，"
            f"然后运行 `{python_cmd()} core/scripts/confirm_stage.py --workdir 软件著作权申请资料 --stage environment --note \"<用户选择>\"`。"
        )


def infer_language(extension_counts: Counter[str], frameworks: list[str]) -> str:
    """Determine the language string from frameworks and file extensions."""
    langs: list[str] = []
    if "Vue" in frameworks:
        langs.append("Vue")
    if "React" in frameworks or "Next.js" in frameworks:
        langs.append("React")
    if extension_counts.get(".ts") or extension_counts.get(".tsx"):
        langs.append("TypeScript")
    if extension_counts.get(".js") or extension_counts.get(".jsx"):
        langs.append("JavaScript")
    if extension_counts.get(".py"):
        langs.append("Python")
    if extension_counts.get(".go"):
        langs.append("Go")
    if extension_counts.get(".rs"):
        langs.append("Rust")
    if extension_counts.get(".java"):
        langs.append("Java")
    if not langs:
        langs = [ext.lstrip(".").upper() for ext, _ in extension_counts.most_common(3)]
    return "、".join(dict.fromkeys(langs)) or "待用户确认"


def infer_run_commands(scripts: dict[str, str], project_type: str = "") -> list[str]:
    """Infer common run commands from npm scripts and project type."""
    commands: list[str] = []

    # npm/pnpm/yarn scripts
    preferred = ["dev", "start", "serve", "preview"]
    for name in preferred:
        if name in scripts:
            commands.append(f"npm run {name}")

    # Python commands
    if "Python" in project_type:
        if not commands:
            commands.append(f"{python_cmd()} app.py")

    # Go commands
    if "Go" in project_type:
        commands.append("go run .")

    return commands


def infer_features(categorized: dict[str, list[str]], routes: list[str]) -> list[str]:
    """Extract feature name candidates from routes, pages, and components."""
    stop = {
        "index",
        "main",
        "app",
        "layout",
        "page",
        "globals",
        "providers",
        "loading",
        "error",
        "not-found",
        "template",
        "default",
        "button",
        "input",
        "label",
        "avatar",
        "card",
        "textarea",
        "scroll area",
    }
    names: list[str] = []
    for route in routes:
        cleaned = route.strip("/").replace("-", " ").replace("_", " ")
        if cleaned and not cleaned.startswith(":") and cleaned.lower() not in stop:
            names.append(cleaned)
    for file in categorized.get("page", [])[:60]:
        route_name = feature_from_page_path(file)
        if route_name and route_name.lower() not in stop:
            names.append(route_name)
    for category in ("api", "component"):
        for file in categorized.get(category, [])[:30]:
            lowered = file.lower()
            if "/ui/" in lowered or "/components/ui/" in lowered:
                continue
            stem = Path(file).stem
            normalized = stem.replace("-", " ").replace("_", " ").strip()
            if normalized.lower() not in stop:
                names.append(normalized)
    unique: list[str] = []
    for name in names:
        normalized = re.sub(r"\s+", " ", name).strip()
        if normalized and normalized not in unique:
            unique.append(normalized)
    return unique[:30]


def feature_from_page_path(file: str) -> str:
    """Extract a human-readable feature name from a page file's path segments."""
    parts = Path(file).parts
    useful: list[str] = []
    for part in parts:
        if part in {"src", "app", "pages", "views", "screens", "frontend", "client", "web"}:
            continue
        if part.startswith("(") and part.endswith(")"):
            continue
        stem = Path(part).stem
        if stem in {"page", "layout", "index", "route", "loading", "error", "globals", "providers"}:
            continue
        if stem.startswith("[") and stem.endswith("]"):
            continue
        useful.append(stem)
    return " ".join(useful[-2:]).replace("-", " ").replace("_", " ").strip()


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze a software project for copyright materials")
    parser.add_argument("--project", required=True, help="Project root directory")
    parser.add_argument("--out", default=None, help="Output JSON path (default: <output_dir>/analysis/project.json)")
    args = parser.parse_args()

    project = Path(args.project)
    if not project.exists():
        raise SystemExit(f"Project not found: {project}")

    config = load_config()
    out = Path(args.out) if args.out else Path(config["output_dir"]) / "analysis" / "project.json"

    check_environment_gate(out)
    result = analyze(project)
    write_json(out, result)

    print(f"OK analysis: {out}")
    print(f"Project: {result['project_name']} ({result['project_type']})")
    print(f"Frameworks: {', '.join(result['frameworks']) or 'unknown'}")
    print(f"Language: {result['language']}")
    print(f"Source files: {result['source']['file_count']}")
    print(f"Source lines: {result['source']['line_count']}")


if __name__ == "__main__":
    main()
