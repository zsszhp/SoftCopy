# Contributing to software-copyright

Thank you for your interest in contributing! This document provides guidelines for contributions.

## How to Contribute

### Report Issues

- Use [GitHub Issues](https://github.com/user/software-copyright/issues) to report bugs or request features.
- Include reproducible steps, expected behavior, and actual behavior.
- For bug reports, attach `环境检查.md` and `环境检查.json` if available.

### Submit Changes

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Run tests: `python -m pytest tests/ -v`
5. Commit with a clear message (see Commit Convention below)
6. Push and create a Pull Request

### Commit Convention

Use [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add support for Rust projects
fix: correct line counting for CRLF files
docs: update Claude Code installation guide
refactor: extract common config loader
test: add unit tests for extract_code_material
chore: update dependencies
```

### Code Style

- Python: Follow [PEP 8](https://peps.python.org/pep-0008/), use `utf-8` encoding
- Maximum line length: 120 characters
- Use type hints for public functions
- All user-facing strings in Chinese should use full-width punctuation

### Adding a New Platform Adapter

当前项目已支持 12 款 AI 编程助手（Codex、Claude Code、Comate、Trae、CodeBuddy、通义灵码/Qoder、MarsCode、Cursor、Windsurf、CodeGeeX、Kwaipilot、Augment）。如需添加新平台适配器：

1. Create a new directory under `adapters/<platform-name>/`
2. Write a `SKILL.md` (or equivalent) following the platform's skill format
3. The workflow instructions in the adapter body should reference `core/scripts/` paths
4. Update `install/install.py` to include the new platform in the `PLATFORMS` dictionary
5. Add platform-specific installation instructions to `docs/platform-guide.md`
6. Update `README.md` and `README.en.md` platform tables and install commands
7. Add tests if the adapter has platform-specific logic

### Testing

- Write unit tests for all new functions in `tests/`
- Test filenames follow `test_<module>.py` convention
- Run the full suite: `python -m pytest tests/ -v`
- Test on Windows, macOS, and Linux when possible

## Code of Conduct

Be respectful, constructive, and inclusive. We are all here to build something useful together.
