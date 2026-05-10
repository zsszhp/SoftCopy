# 平台安装指南

software-copyright 支持 Codex、Claude Code、Comate、Trae、CodeBuddy、通义灵码/Qoder、MarsCode、Cursor、Windsurf、CodeGeeX、Kwaipilot 和 Augment 共 12 款 AI 编程助手。本文详细说明每个平台的安装步骤和常见问题。

## 通用安装（推荐）

使用内置安装脚本，自动检测当前平台并部署：

```bash
python install/install.py
```

安装脚本会按以下顺序检测平台：
1. 检查 `~/.codex` 目录 -> Codex
2. 检查 `~/.claude` 目录 -> Claude Code
3. 检查 `~/.codebuddy` 目录 -> CodeBuddy
4. 检查 `~/.codeium/windsurf` 目录 -> Windsurf
5. 检查当前项目 `.comate` 目录 -> Comate
6. 检查当前项目 `.trae` 目录 -> Trae
7. 检查当前项目 `.agents` 目录 -> Qoder / CodeGeeX / Kwaipilot
8. 检查当前项目 `.marscode` 目录 -> MarsCode
9. 检查当前项目 `.cursor` 目录 -> Cursor
10. 检查当前项目 `.augment` 目录 -> Augment

如果自动检测失败，请用 `--platform` 参数手动指定。

---

## Codex (OpenAI)

### 安装方式一：使用安装脚本

```bash
python install/install.py --platform codex
```

### 安装方式二：手动复制

```bash
# 创建 Codex skills 目录
mkdir -p ~/.codex/skills/software-copyright

# 复制核心工作流
cp -R core ~/.codex/skills/software-copyright/

# 复制 Codex 适配器
cp adapters/codex/SKILL.md ~/.codex/skills/software-copyright/
cp -R adapters/codex/agents ~/.codex/skills/software-copyright/
```

### 验证安装

确认以下文件存在：

```text
~/.codex/skills/software-copyright/SKILL.md
~/.codex/skills/software-copyright/core/scripts/check_environment.py
```

### 使用

在 Codex 中打开项目，输入：

```
使用 software-copyright 生成当前项目的软件著作权申请资料
```

### 安装到特定项目

如果只想让某个项目使用，安装到项目内 `.codex/skills/`：

```bash
mkdir -p <你的项目>/.codex/skills/software-copyright
cp -R core adapters/codex/SKILL.md adapters/codex/agents <你的项目>/.codex/skills/software-copyright/
```

### 常见问题

**Q: 安装后 Codex 没有识别到 skill？**

A: 重新打开 Codex 会话，或刷新 skill 列表。确保 `SKILL.md` 在正确路径下。

**Q: Codex 调用脚本时提示找不到 `core/scripts/`？**

A: 确认 `core/` 目录完整复制到了 skills 目录下，没有遗漏子目录。

---

## Claude Code (Anthropic)

### 安装方式一：使用安装脚本

```bash
python install/install.py --platform claude-code
```

安装脚本会自动将适配器内容追加到项目或用户级 `CLAUDE.md`。

### 安装方式二：手动追加到 CLAUDE.md

**项目级**（推荐，只影响当前项目）：

```bash
cat adapters/claude-code/CLAUDE.md >> CLAUDE.md
```

**用户级**（影响所有项目）：

```bash
mkdir -p ~/.claude
cat adapters/claude-code/CLAUDE.md >> ~/.claude/CLAUDE.md
```

### 安装方式三：符号链接

```bash
# 项目级
ln -s /path/to/software-copyright/adapters/claude-code/CLAUDE.md ./CLAUDE.md

# 用户级
ln -s /path/to/software-copyright/adapters/claude-code/CLAUDE.md ~/.claude/CLAUDE.md
```

### 验证安装

打开 Claude Code 会话，检查 `CLAUDE.md` 中是否包含 `# Software Copyright Materials Generator` 内容。

### 使用

在 Claude Code 中打开项目，输入：

```
帮我生成软著申请资料
```

### 常见问题

**Q: 项目级和用户级 CLAUDE.md 同时存在，以哪个为准？**

A: Claude Code 会同时读取两者。如果内容重复，项目级优先生效。建议只在一个地方安装。

**Q: 脚本路径不对，提示 `scripts/` 找不到？**

A: Claude Code 适配器使用 `core/scripts/` 路径前缀。确保 `core/` 目录在项目根目录或 skill 目录下可访问。如果使用符号链接方式，确保链接目标正确。

**Q: 如何卸载？**

A: 从 `CLAUDE.md` 中删除 `# Software Copyright Materials Generator` 及其下方所有内容即可。

---

## Comate (百度)

### 安装方式一：使用安装脚本

```bash
cd <你的项目目录>
python install/install.py --platform comate
```

### 安装方式二：手动复制

```bash
# 项目级安装
mkdir -p <你的项目目录>/.comate/skills/software-copyright
cp -R core <你的项目目录>/.comate/skills/software-copyright/
cp adapters/comate/SKILL.md <你的项目目录>/.comate/skills/software-copyright/
```

### 验证安装

确认以下文件存在：

```text
<你的项目目录>/.comate/skills/software-copyright/SKILL.md
<你的项目目录>/.comate/skills/software-copyright/core/scripts/check_environment.py
```

### 使用

在 Comate 中打开项目，输入：

```
帮我生成软著申请资料
```

### 常见问题

**Q: 安装到项目级后其他项目无法使用？**

A: Comate 的 skill 是项目级的。如果需要在多个项目使用，每个项目都需要安装。也可以在用户级 Comate 配置目录中安装。

**Q: Comate 不识别 SKILL.md？**

A: 确认 Comate 版本支持 skill 功能。检查 `.comate/skills/` 目录结构是否符合 Comate 的预期格式。

---

## Trae (字节跳动)

### 安装方式一：使用安装脚本

```bash
cd <你的项目目录>
python install/install.py --platform trae
```

### 安装方式二：手动复制

```bash
# 项目级安装
mkdir -p <你的项目目录>/.trae/skills/software-copyright
cp -R core <你的项目目录>/.trae/skills/software-copyright/
cp adapters/trae/SKILL.md <你的项目目录>/.trae/skills/software-copyright/
```

### 验证安装

确认以下文件存在：

```text
<你的项目目录>/.trae/skills/software-copyright/SKILL.md
<你的项目目录>/.trae/skills/software-copyright/core/scripts/check_environment.py
```

### 使用

在 Trae 中打开项目，输入：

```
帮我生成软著申请资料
```

### 常见问题

**Q: Trae 的 skill 目录在哪里？**

A: 默认在项目根目录的 `.trae/skills/` 下。部分版本可能支持用户级目录，请参考 Trae 官方文档。

**Q: 安装后 Trae 不触发 skill？**

A: 确保 `.trae/skills/software-copyright/SKILL.md` 存在且内容完整。重启 Trae 会话后重试。

---

## CodeBuddy (腾讯)

### 安装方式一：使用安装脚本

```bash
python install/install.py --platform codebuddy
```

安装脚本默认将适配器部署到用户级 `~/.codebuddy/skills/` 目录。如需项目级安装，请使用手动方式。

### 安装方式二：手动复制

**用户级安装**（推荐，所有项目可用）：

```bash
# 创建 CodeBuddy skills 目录
mkdir -p ~/.codebuddy/skills/software-copyright

# 复制核心工作流
cp -R core ~/.codebuddy/skills/software-copyright/

# 复制 CodeBuddy 适配器
cp adapters/codebuddy/SKILL.md ~/.codebuddy/skills/software-copyright/
```

**项目级安装**（仅当前项目可用）：

```bash
mkdir -p <你的项目目录>/.codebuddy/skills/software-copyright
cp -R core <你的项目目录>/.codebuddy/skills/software-copyright/
cp adapters/codebuddy/SKILL.md <你的项目目录>/.codebuddy/skills/software-copyright/
```

### 验证安装

确认以下文件存在：

```text
~/.codebuddy/skills/software-copyright/SKILL.md
~/.codebuddy/skills/software-copyright/core/scripts/check_environment.py
```

### 使用

在 CodeBuddy 中打开项目，输入：

```
帮我生成软著申请资料
```

### 常见问题

**Q: CodeBuddy 不识别 SKILL.md？**

A: 确认 CodeBuddy 版本支持 skill 功能。检查 `.codebuddy/skills/` 目录结构是否符合 CodeBuddy 的预期格式。

---

## 通义灵码 / Qoder (阿里)

### 安装方式一：使用安装脚本

```bash
cd <你的项目目录>
python install/install.py --platform qoder
```

### 安装方式二：手动复制

```bash
# 项目级安装（安装到 .agents/skills/ 目录）
mkdir -p <你的项目目录>/.agents/skills/software-copyright
cp -R core <你的项目目录>/.agents/skills/software-copyright/
cp adapters/qoder/SKILL.md <你的项目目录>/.agents/skills/software-copyright/
```

### AGENTS.md 兼容

通义灵码 / Qoder 同时支持 `AGENTS.md` 文件。如果你已在项目根目录使用 `AGENTS.md`，可以将适配器内容追加到 `AGENTS.md` 中，也可以继续使用 `.agents/skills/` 目录安装。

### 验证安装

确认以下文件存在：

```text
<你的项目目录>/.agents/skills/software-copyright/SKILL.md
<你的项目目录>/.agents/skills/software-copyright/core/scripts/check_environment.py
```

### 使用

在通义灵码 / Qoder 中打开项目，输入：

```
帮我生成软著申请资料
```

### 常见问题

**Q: .agents/skills/ 和 .comate/skills/ 有什么区别？**

A: `.agents/skills/` 是 Agent Skills 开放标准的目录，被 Qoder、CodeGeeX、Kwaipilot 等多个平台共用。`.comate/skills/` 是百度 Comate 专用的目录。

---

## MarsCode / 豆包 (字节跳动)

### 安装方式一：使用安装脚本

```bash
cd <你的项目目录>
python install/install.py --platform marscode
```

### 安装方式二：手动复制

```bash
# 项目级安装
mkdir -p <你的项目目录>/.marscode/skills/software-copyright
cp -R core <你的项目目录>/.marscode/skills/software-copyright/
cp adapters/marscode/SKILL.md <你的项目目录>/.marscode/skills/software-copyright/
```

### 验证安装

确认以下文件存在：

```text
<你的项目目录>/.marscode/skills/software-copyright/SKILL.md
<你的项目目录>/.marscode/skills/software-copyright/core/scripts/check_environment.py
```

### 使用

在 MarsCode 中打开项目，输入：

```
帮我生成软著申请资料
```

### 常见问题

**Q: MarsCode 和 Trae 有什么区别？**

A: 两者都是字节跳动旗下产品，但属于不同的 AI 编程助手。Trae 有独立的 `.trae/skills/` 目录，MarsCode 使用 `.marscode/skills/` 目录。请根据你使用的工具选择对应的适配器。

---

## Cursor (Cursor Inc.)

### 安装方式一：使用安装脚本

```bash
cd <你的项目目录>
python install/install.py --platform cursor
```

### 安装方式二：手动复制

```bash
# 项目级安装
mkdir -p <你的项目目录>/.cursor/skills/software-copyright
cp -R core <你的项目目录>/.cursor/skills/software-copyright/
cp adapters/cursor/SKILL.md <你的项目目录>/.cursor/skills/software-copyright/
```

### 验证安装

确认以下文件存在：

```text
<你的项目目录>/.cursor/skills/software-copyright/SKILL.md
<你的项目目录>/.cursor/skills/software-copyright/core/scripts/check_environment.py
```

### 使用

在 Cursor 中打开项目，输入：

```
帮我生成软著申请资料
```

### 常见问题

**Q: Cursor 也扫描 .agents/skills/ 目录？**

A: 是的，Cursor 支持跨代理兼容，会自动扫描 `.agents/skills/`、`.claude/skills/`、`.codex/skills/` 等目录。但建议使用 `.cursor/skills/` 目录以确保最佳兼容性。

---

## Windsurf (Codeium)

### 安装方式一：使用安装脚本

```bash
python install/install.py --platform windsurf
```

安装脚本默认将适配器部署到用户级 `~/.codeium/windsurf/skills/` 目录。如需项目级安装，请使用手动方式。

### 安装方式二：手动复制

**用户级安装**（推荐，所有项目可用）：

```bash
# 创建 Windsurf skills 目录
mkdir -p ~/.codeium/windsurf/skills/software-copyright

# 复制核心工作流
cp -R core ~/.codeium/windsurf/skills/software-copyright/

# 复制 Windsurf 适配器
cp adapters/windsurf/SKILL.md ~/.codeium/windsurf/skills/software-copyright/
```

**项目级安装**（仅当前项目可用）：

```bash
mkdir -p <你的项目目录>/.windsurf/skills/software-copyright
cp -R core <你的项目目录>/.windsurf/skills/software-copyright/
cp adapters/windsurf/SKILL.md <你的项目目录>/.windsurf/skills/software-copyright/
```

### 验证安装

确认以下文件存在：

```text
~/.codeium/windsurf/skills/software-copyright/SKILL.md
~/.codeium/windsurf/skills/software-copyright/core/scripts/check_environment.py
```

### 使用

在 Windsurf 中打开项目，输入：

```
帮我生成软著申请资料
```

### 常见问题

**Q: Windsurf 也扫描 .agents/skills/ 目录？**

A: 是的，Windsurf 支持跨代理兼容，会自动扫描 `.agents/skills/` 和 `.claude/skills/` 目录。但建议使用 `.windsurf/skills/` 目录以确保最佳兼容性。

---

## CodeGeeX (智谱 AI)

### 安装方式一：使用安装脚本

```bash
cd <你的项目目录>
python install/install.py --platform codegeex
```

### 安装方式二：手动复制

```bash
# 项目级安装（安装到 .agents/skills/ 目录，遵循 Agent Skills 开放标准）
mkdir -p <你的项目目录>/.agents/skills/software-copyright
cp -R core <你的项目目录>/.agents/skills/software-copyright/
cp adapters/agents-skills/SKILL.md <你的项目目录>/.agents/skills/software-copyright/
```

### 验证安装

确认以下文件存在：

```text
<你的项目目录>/.agents/skills/software-copyright/SKILL.md
<你的项目目录>/.agents/skills/software-copyright/core/scripts/check_environment.py
```

### 使用

在 CodeGeeX 中打开项目，输入：

```
帮我生成软著申请资料
```

### 常见问题

**Q: CodeGeeX 支持 .agents/skills/ 目录吗？**

A: CodeGeeX 遵循 Agent Skills 开放标准，支持 `.agents/skills/` 目录。如果 CodeGeeX 不自动扫描该目录，请检查 CodeGeeX 版本是否支持 skill 功能。

---

## Kwaipilot (快手)

### 安装方式一：使用安装脚本

```bash
cd <你的项目目录>
python install/install.py --platform kwaipilot
```

### 安装方式二：手动复制

```bash
# 项目级安装（安装到 .agents/skills/ 目录，遵循 Agent Skills 开放标准）
mkdir -p <你的项目目录>/.agents/skills/software-copyright
cp -R core <你的项目目录>/.agents/skills/software-copyright/
cp adapters/agents-skills/SKILL.md <你的项目目录>/.agents/skills/software-copyright/
```

### 验证安装

确认以下文件存在：

```text
<你的项目目录>/.agents/skills/software-copyright/SKILL.md
<你的项目目录>/.agents/skills/software-copyright/core/scripts/check_environment.py
```

### 使用

在 Kwaipilot 中打开项目，输入：

```
帮我生成软著申请资料
```

### 常见问题

**Q: Kwaipilot 和 CodeGeeX 共用同一个适配器？**

A: 是的，Kwaipilot 和 CodeGeeX 都遵循 Agent Skills 开放标准，使用相同的 `.agents/skills/` 目录。它们共用 `adapters/agents-skills/` 适配器。

---

## Augment (Augment Code)

### 安装方式一：使用安装脚本

```bash
cd <你的项目目录>
python install/install.py --platform augment
```

### 安装方式二：手动复制

```bash
# 项目级安装
mkdir -p <你的项目目录>/.augment/skills/software-copyright
cp -R core <你的项目目录>/.augment/skills/software-copyright/
cp adapters/augment/SKILL.md <你的项目目录>/.augment/skills/software-copyright/
```

### 验证安装

确认以下文件存在：

```text
<你的项目目录>/.augment/skills/software-copyright/SKILL.md
<你的项目目录>/.augment/skills/software-copyright/core/scripts/check_environment.py
```

### 使用

在 Augment 中打开项目，输入：

```
帮我生成软著申请资料
```

---

## 添加新平台适配器

如果你使用的 AI 编程助手不在支持列表中，可以自行创建适配器：

1. 在 `adapters/` 下创建新目录，如 `adapters/new-platform/`
2. 参考已有适配器编写入口文件（SKILL.md 或其他格式）
3. 入口文件中引用 `core/scripts/` 下的脚本
4. 在 `install/install.py` 的 `PLATFORMS` 字典中添加新平台配置
5. 提交 PR 贡献回社区

---

## 查看支持的平台列表

```bash
python install/install.py --list
```

输出示例：

```text
Supported platforms:

  codex            Codex (OpenAI)
                   Install to ~/.codex/skills/software-copyright/

  claude-code      Claude Code (Anthropic)
                   Append instructions to project or user CLAUDE.md

  comate           Comate (百度)
                   Install to .comate/skills/software-copyright/ in current project

  trae             Trae (字节跳动)
                   Install to .trae/skills/software-copyright/ in current project

  codebuddy        CodeBuddy (腾讯)
                   Install to ~/.codebuddy/skills/software-copyright/ (user-level) or .codebuddy/skills/software-copyright/ (project-level)

  qoder            Qoder / 通义灵码 (阿里)
                   Install to .agents/skills/software-copyright/ in current project (also compatible with AGENTS.md)

  marscode         MarsCode / 豆包 (字节跳动)
                   Install to .marscode/skills/software-copyright/ in current project

  cursor           Cursor (Cursor Inc.)
                   Install to .cursor/skills/software-copyright/ in current project

  windsurf         Windsurf (Codeium)
                   Install to ~/.codeium/windsurf/skills/software-copyright/ (user-level) or .windsurf/skills/software-copyright/ (project-level)

  codegeex         CodeGeeX (智谱 AI)
                   Install to .agents/skills/software-copyright/ in current project (Agent Skills open standard)

  kwaipilot        Kwaipilot (快手)
                   Install to .agents/skills/software-copyright/ in current project (Agent Skills open standard)

  augment          Augment (Augment Code)
                   Install to .augment/skills/software-copyright/ in current project
```
