"""Tests for core/scripts/analyze_project.py"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "core" / "scripts"))

from analyze_project import (
    classify,
    detect_frameworks,
    extract_route_paths,
    feature_from_page_path,
    infer_features,
    infer_language,
    infer_project_type,
    infer_run_commands,
    load_go_module,
    load_package,
    load_python_deps,
    normalize_title,
)
from common import write_json


class TestClassify:
    def test_entry_file(self, tmp_path: Path):
        p = tmp_path / "src" / "main.ts"
        assert classify(p, tmp_path) == "entry"

    def test_route_file(self, tmp_path: Path):
        p = tmp_path / "src" / "router" / "index.ts"
        assert classify(p, tmp_path) == "route"

    def test_page_file(self, tmp_path: Path):
        p = tmp_path / "src" / "pages" / "Home.vue"
        assert classify(p, tmp_path) == "page"

    def test_component_file(self, tmp_path: Path):
        p = tmp_path / "src" / "components" / "Button.vue"
        assert classify(p, tmp_path) == "component"

    def test_api_file(self, tmp_path: Path):
        p = tmp_path / "src" / "api" / "user.ts"
        assert classify(p, tmp_path) == "api"

    def test_state_file(self, tmp_path: Path):
        p = tmp_path / "src" / "store" / "index.ts"
        assert classify(p, tmp_path) == "state"

    def test_utility_file(self, tmp_path: Path):
        p = tmp_path / "src" / "utils" / "format.ts"
        assert classify(p, tmp_path) == "utility"

    def test_style_file(self, tmp_path: Path):
        p = tmp_path / "src" / "styles" / "main.css"
        assert classify(p, tmp_path) == "style"

    def test_generic_source(self, tmp_path: Path):
        p = tmp_path / "src" / "config" / "setup.ts"
        assert classify(p, tmp_path) == "source"


class TestExtractRoutePaths:
    def test_vue_route(self, tmp_path: Path):
        p = tmp_path / "router.ts"
        p.write_text('path: "/users"', encoding="utf-8")
        routes = extract_route_paths(p)
        assert "/users" in routes

    def test_react_route(self, tmp_path: Path):
        p = tmp_path / "routes.tsx"
        p.write_text('<Route path="/dashboard" />', encoding="utf-8")
        routes = extract_route_paths(p)
        assert "/dashboard" in routes

    def test_href(self, tmp_path: Path):
        p = tmp_path / "link.html"
        p.write_text('href="/about"', encoding="utf-8")
        routes = extract_route_paths(p)
        assert "/about" in routes

    def test_no_routes(self, tmp_path: Path):
        p = tmp_path / "util.ts"
        p.write_text("export function add(a, b) { return a + b; }", encoding="utf-8")
        routes = extract_route_paths(p)
        assert routes == []


class TestInferLanguage:
    from collections import Counter

    def test_vue_typescript(self):
        from collections import Counter
        exts = Counter({".vue": 10, ".ts": 20})
        result = infer_language(exts, ["Vue"])
        assert "Vue" in result
        assert "TypeScript" in result

    def test_python_project(self):
        from collections import Counter
        exts = Counter({".py": 50})
        result = infer_language(exts, [])
        assert "Python" in result

    def test_empty_returns_default(self):
        from collections import Counter
        result = infer_language(Counter(), [])
        assert result  # should return something, not crash


class TestInferProjectType:
    from collections import Counter

    def test_node_project(self):
        from collections import Counter
        result = infer_project_type({"name": "test"}, {}, {}, Counter(), Path("."))
        assert "Node.js" in result

    def test_python_project(self):
        from collections import Counter
        result = infer_project_type(None, {"django": "4.0"}, {}, Counter(), Path("."))
        assert "Python" in result


class TestInferRunCommands:
    def test_npm_dev(self):
        result = infer_run_commands({"dev": "vite", "build": "vite build"}, "Node.js")
        assert "npm run dev" in result

    def test_python_fallback(self):
        result = infer_run_commands({}, "Python")
        assert any("python" in cmd for cmd in result)


class TestFeatureFromPagePath:
    def test_simple_page(self):
        result = feature_from_page_path("src/pages/UserManagement.vue")
        assert "UserManagement" in result

    def test_nested_page(self):
        result = feature_from_page_path("src/app/settings/profile/page.tsx")
        assert "settings" in result.lower() or "profile" in result.lower()


class TestLoadPackage:
    def test_finds_package_json(self, tmp_path: Path):
        pkg = {"name": "test-app", "version": "1.0.0"}
        (tmp_path / "package.json").write_text(json.dumps(pkg), encoding="utf-8")
        result, path = load_package(tmp_path)
        assert result is not None
        assert result["name"] == "test-app"

    def test_no_package_json(self, tmp_path: Path):
        result, path = load_package(tmp_path)
        assert result is None
        assert path is None


class TestLoadPythonDeps:
    def test_requirements_txt(self, tmp_path: Path):
        (tmp_path / "requirements.txt").write_text("django==4.0\nflask\n", encoding="utf-8")
        deps = load_python_deps(tmp_path)
        assert "django" in deps
        assert "flask" in deps

    def test_empty_project(self, tmp_path: Path):
        deps = load_python_deps(tmp_path)
        assert deps == {}


class TestLoadGoModule:
    def test_go_mod(self, tmp_path: Path):
        (tmp_path / "go.mod").write_text(
            "module example.com/myapp\n\nrequire (\n\tgithub.com/gin-gonic/gin v1.9.0\n)\n",
            encoding="utf-8",
        )
        deps = load_go_module(tmp_path)
        assert "github.com/gin-gonic/gin" in deps

    def test_empty_project(self, tmp_path: Path):
        deps = load_go_module(tmp_path)
        assert deps == {}
