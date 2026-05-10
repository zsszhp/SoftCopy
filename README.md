<!-- 
  README.md - software-copyright 中文主文档
  项目名称：software-copyright - 跨平台软著申请资料生成工具
  仓库地址：https://github.com/zsszhp/SoftCopy
  注意：本文件为中文主文档，英文版见 README.en.md
-->

[English](README.en.md)

# software-copyright - 跨平台软著申请资料生成工具

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Platforms](https://img.shields.io/badge/Platforms-12%20AI%20Assistants-green.svg)](docs/platform-guide.md)

**从真实项目自动生成中国软件著作权申请所需的全套材料（操作手册、代码材料、申请表信息）**

> **本项目完全免费。请不要相信任何使用本项目包装出来的付费服务。**

---

## 目录

- [功能亮点](#功能亮点)
- [为什么需要这个工具](#为什么需要这个工具)
- [架构](#架构)
- [快速开始](#快速开始)
- [演示截图](#演示截图)
- [支持平台](#支持平台)
- [运行要求](#运行要求)
- [工作流概览](#工作流概览)
- [代码材料说明](#代码材料说明)
- [生成文件使用说明](#生成文件使用说明)
- [官网填报与提交](#官网填报与提交)
- [配置](#配置)
- [项目结构](#项目结构)
- [与原项目对比](#与原项目对比)
- [隐私与安全](#隐私与安全)
- [详细文档](#详细文档)
- [参与贡献](#参与贡献)
- [致谢](#致谢)
- [免责声明](#免责声明)
- [开源协议](#开源协议)

---

## 功能亮点

- **跨平台支持**：适配 Codex、Claude Code、Comate、Trae、CodeBuddy、通义灵码/Qoder、MarsCode、Cursor、Windsurf、CodeGeeX、Kwaipilot、Augment 共 12 款 AI 编程助手，一套核心 + 多端适配器
- **只抽真实代码**：代码材料只来自开发者已有项目，禁止 AI 编造源码，适合对材料真实性敏感的开发者
- **7 道人工门禁**：环境确认、业务理解、申请表字段、代码选择、截图方式、Markdown 确认、最终验证，关键节点必须用户确认
- **自动项目分析**：自动识别框架、路由、页面、组件、入口文件，推断软件名称、功能候选和运行环境
- **多项目类型**：支持 Vue、React、Next.js、Nuxt、Svelte、Astro、Angular 等前端项目，也可处理 Python、Java 等后端项目
- **本地生成可控**：默认在当前项目目录生成材料，代码、文档和草稿都留在本地，不上传任何数据
- **一键安装部署**：提供 `install.py` 安装脚本，自动检测当前平台并部署对应适配器
- **开源 MIT 协议**：可自由使用、修改和分发

## 为什么需要这个工具

<!-- 说明工具诞生的背景和解决的问题 -->

软件著作权申请本身并不复杂，真正麻烦的是整理材料：申请表字段要写对，操作手册要像样，代码材料要按规则截取，软件名称、版本号、页数还要保持一致。很多开发者最后会把这件事交给付费代办或资料整理服务，花钱买的往往也只是这些文档整理工作。

这个工具的目标很直接：

- **不再为整理软著材料额外付费**——从项目分析、业务理解、申请表信息、操作手册到代码材料，一套流程跑完，不再依赖外部代办
- **不用把代码交给外部商家**——所有脚本在本地运行，代码、文档和草稿都留在本地，不需要把项目源码和产品细节交给第三方来回沟通
- **关键节点都让你确认**——7 道强制人工门禁，业务口径、申请表字段、代码选择、最终草稿都会停下来让你确认，减少材料写偏的风险

## 架构

```text
┌────────────────────────────────────────────────────────────┐
│                     AI Coding Assistant                     │
│  (Codex / Claude Code / Comate / Trae /     │
│   CodeBuddy / Qoder / MarsCode /            │
│   Cursor / Windsurf / CodeGeeX /            │
│   Kwaipilot / Augment)                      │
└──────────────┬─────────────────────────────┬───────────────┘
               │                             │
    ┌──────────▼──────────┐     ┌───────────▼───────────┐
    │     adapters/        │     │       core/            │
    │  ┌──────────────┐   │     │  ┌──────────────────┐  │
│  │ codex/       │   │     │  │ scripts/         │  │
    │  │ claude-code/ │   │     │  │  - analyze        │  │
    │  │ comate/      │◄──┼─────┼──┤  - extract        │  │
    │  │ trae/        │   │     │  │  - generate        │  │
    │  │ codebuddy/   │   │     │  │  - build          │  │
    │  │ qoder/       │   │     │  │  - confirm         │  │
    │  │ marscode/    │   │     │  └──────────────────┘  │
    │  │ cursor/      │   │     │  references/            │
    │  │ windsurf/    │   │     │  vendor/docx-toolkit    │
    │  │ agents-skills│   │     └─────────────────────────┘
    │  │ augment/     │   │
    │  SKILL.md / CLAUDE.md    │  │  - confirm         │  │
    └─────────────────────┘     │  └──────────────────┘  │
                                │  references/            │
                                │  vendor/docx-toolkit    │
                                └─────────────────────────┘
```

**core/** 包含平台无关的工作流脚本、领域参考文档和 DOCX 生成工具。**adapters/** 包含各平台的入口文件（SKILL.md / CLAUDE.md），负责将通用工作流对接到特定 AI 编程助手。

## 快速开始

<!-- 提供三种安装方式：自动安装、手动安装、非Git用户 -->

### 1. 克隆仓库

**使用 Git（推荐）：**

```bash
git clone https://github.com/zsszhp/SoftCopy.git
cd SoftCopy
```

**不使用 Git：**

打开 GitHub 仓库页面 [https://github.com/zsszhp/SoftCopy](https://github.com/zsszhp/SoftCopy)，点击绿色的 `Code` 按钮，再点击 `Download ZIP`。下载后解压，进入解压出来的目录。

进入目录后，应能看到 `core/` 和 `adapters/` 文件夹。

### 2. 安装到你的平台

```bash
# 自动检测平台并安装（推荐）
python install/install.py

# 或指定平台
python install/install.py --platform codex         # Codex (OpenAI)
python install/install.py --platform claude-code    # Claude Code (Anthropic)
python install/install.py --platform comate         # Comate (百度)
python install/install.py --platform trae           # Trae (字节跳动)
python install/install.py --platform codebuddy      # CodeBuddy (腾讯)
python install/install.py --platform qoder          # Qoder / 通义灵码 (阿里)
python install/install.py --platform marscode       # MarsCode / 豆包 (字节跳动)
python install/install.py --platform cursor         # Cursor
python install/install.py --platform windsurf       # Windsurf (Codeium)
python install/install.py --platform codegeex       # CodeGeeX (智谱 AI)
python install/install.py --platform kwaipilot      # Kwaipilot (快手)
python install/install.py --platform augment        # Augment
```

Windows 用户也可以使用 PowerShell：

```powershell
.\install\install.ps1 -Platform codex
```

Linux/macOS 用户也可以使用 Shell：

```bash
bash install/install.sh --platform codex
```

### 3. 使用

在 AI 编程助手中打开你的项目，输入：

```
帮我生成软著申请资料
```

AI 会按流程引导你确认关键信息，并在当前项目目录下生成 `软件著作权申请资料/`。

## 演示截图

<!-- 截图资源待补充，后续添加实际运行截图 -->

> 截图正在准备中。你可以参考原项目 [SoftwareCopyright-Skill](https://github.com/Fokkyp/SoftwareCopyright-Skill) 中的演示截图了解工作流界面。

## 支持平台

| 平台 | 安装方式 | 适配器目录 |
| --- | --- | --- |
| **Codex** (OpenAI) | `install.py --platform codex` 或手动复制到 `~/.codex/skills/software-copyright/` | `adapters/codex/` |
| **Claude Code** (Anthropic) | `install.py --platform claude-code` 或追加到 `CLAUDE.md` | `adapters/claude-code/` |
| **Comate** (百度) | `install.py --platform comate` 或复制到 `.comate/skills/software-copyright/` | `adapters/comate/` |
| **Trae** (字节跳动) | `install.py --platform trae` 或复制到 `.trae/skills/software-copyright/` | `adapters/trae/` |
| **CodeBuddy** (腾讯) | `install.py --platform codebuddy` 或复制到 `~/.codebuddy/skills/software-copyright/` | `adapters/codebuddy/` |
| **Qoder / 通义灵码** (阿里) | `install.py --platform qoder` 或复制到 `.agents/skills/software-copyright/` | `adapters/qoder/` |
| **MarsCode / 豆包** (字节跳动) | `install.py --platform marscode` 或复制到 `.marscode/skills/software-copyright/` | `adapters/marscode/` |
| **Cursor** (Cursor Inc.) | `install.py --platform cursor` 或复制到 `.cursor/skills/software-copyright/` | `adapters/cursor/` |
| **Windsurf** (Codeium) | `install.py --platform windsurf` 或复制到 `~/.codeium/windsurf/skills/software-copyright/` | `adapters/windsurf/` |
| **CodeGeeX** (智谱 AI) | `install.py --platform codegeex` 或复制到 `.agents/skills/software-copyright/` | `adapters/agents-skills/` |
| **Kwaipilot** (快手) | `install.py --platform kwaipilot` 或复制到 `.agents/skills/software-copyright/` | `adapters/agents-skills/` |
| **Augment** (Augment Code) | `install.py --platform augment` 或复制到 `.augment/skills/software-copyright/` | `adapters/augment/` |

详细安装说明见 [平台安装指南](docs/platform-guide.md)。

## 运行要求

### 必需

- **Python 3.8+**：工作流脚本依赖 Python 运行
- **项目源码**：代码材料必须从真实项目中抽取

### 可选

- **python-docx**：更规范的 DOCX 生成（`pip install python-docx`）
- **pandoc**：DOCX 预览和兜底转换
- **.NET SDK**：完整 DOCX OpenXML 环境和校验能力
- **Chrome DevTools MCP**：自动截取网页截图
- **Computer Use**：桌面应用截图

## 工作流概览

<!-- 11步工作流 + 7道人工门禁的核心流程 -->

1. **环境检查** -- 检测 DOCX 生成能力，用户确认环境
2. **定位项目** -- 扫描当前目录，找到项目根目录
3. **分析项目** -- 识别框架、语言、路由、页面、组件
4. **业务理解** -- 收集项目证据，模型研判行业和功能，用户确认
5. **确认申请表字段** -- 软件名称、版本号、著作权人、环境等，用户确认
6. **代码文件选择** -- 生成候选清单，模型选择，用户确认
7. **生成 Markdown 草稿** -- 代码材料、申请表信息、操作手册
8. **截图** -- 用户选择截图方式，获取或跳过截图
9. **用户确认 Markdown** -- 整体确认所有草稿
10. **生成正式 Word/TXT** -- DOCX 操作手册、代码材料、申请表 TXT
11. **三轮验证** -- 文件完整性、代码真实性、业务真实性、一致性

详细工作流说明见 [工作流详解](docs/workflow.md)。

## 代码材料说明

<!-- 明确声明代码真实性原则，符合软著申请规范 -->

依据软件著作权申请材料要求，代码鉴别材料应来自申请软件本身。本工具不通过 AI 生成项目代码，也不编造不存在的源码内容。

本工具的作用是帮助开发者从已有项目中理解业务、选择代码文件、提取前后代码材料，并整理为便于编辑和提交的文档格式。开发者应在提交前自行核对：

- 代码材料是否来自真实项目
- 软件名称和版本号是否与申请表保持一致
- 代码页数是否满足鉴别材料要求

## 生成文件使用说明

<!-- 说明生成的各文件的用途和提交前的处理方式 -->

工作流完成后，在当前项目目录下会生成：

```text
软件著作权申请资料/
├── 草稿/                          # 可审阅的 Markdown 中间文件
│   ├── 业务理解.md
│   ├── 申请表信息.md
│   ├── 操作手册.md
│   ├── 代码-前30页.md
│   ├── 代码-后30页.md
│   └── ...
├── analysis/                      # 项目分析数据
│   └── project.json
└── 正式资料/                       # 最终提交材料
    ├── 申请表信息.txt              # 官网填报对照文件
    ├── <软件名称>_操作手册.docx    # 操作手册 Word
    ├── <软件名称>-代码(前30页).docx
    ├── <软件名称>-代码(后30页).docx
    └── 生成报告.md
```

### 各文件用途

- **`申请表信息.txt`**：填报辅助文件，用来帮助你在官网填写申请表，**不是直接上传的申请材料**。打开后可对照复制软件名称、版本号、开发环境等字段到官网对应位置。
- **`操作手册.docx`**：本地编辑稿，方便你在 Word、WPS 或 Pages 中继续修改。
- **`代码(前30页).docx` / `代码(后30页).docx`**：从真实项目源码中抽取的代码材料。
- **不足 60 页时**：生成 `代码-全部.docx`，不再分前后。

### 提交前：DOCX 转 PDF

中国版权保护中心要求上传 PDF 格式的申请材料。转换方法：

**方法一：Word / WPS 另存为**

打开 DOCX 文件，选择"另存为"或"导出"，格式选 PDF。

**方法二：LibreOffice 命令行**

```bash
libreoffice --headless --convert-to pdf <文件名>.docx
```

**方法三：pandoc + LaTeX**

```bash
pandoc <文件名>.docx -o <文件名>.pdf
```

需要转换为 PDF 的文件：

- `操作手册.docx`
- `代码(前30页).docx`（和后 30 页）
- 不足 60 页时生成的全部代码材料

申请人身份证明、权属证明、委托材料等其他文件，请按官网页面要求另行准备并上传。

## 官网填报与提交

<!-- 提供完整的申请流程指引和官方入口 -->

### 官方入口

- 中国版权保护中心：https://www.ccopyright.com.cn/
- 著作权登记系统：https://register.ccopyright.com.cn/login.html
- 法规依据：《计算机软件著作权登记办法》：https://www.gov.cn/zhengce/2002-02/20/content_5724627.htm

官方页面可能会调整，实际填报时以官网当前页面为准。

### 申请流程

1. 打开中国版权保护中心官网，进入著作权登记系统
2. 注册或登录账号，并按页面提示完成实名认证
3. 进入软件著作权相关业务，选择"计算机软件著作权登记申请"
4. 在线填写申请表。可以打开本工具生成的 `正式资料/申请表信息.txt`，把软件名称、版本号、开发完成日期、开发环境、运行环境、功能说明等内容复制到官网对应字段
5. 上传申请材料。根据官网要求上传 PDF 格式文件和其他证明材料
6. 核对信息无误后提交申请，并按官网提示查看受理、补正或登记结果

## 配置

<!-- 通过环境变量调整工具行为 -->

可通过环境变量调整行为：

| 环境变量 | 默认值 | 说明 |
| --- | --- | --- |
| `SC_OUTPUT_DIR` | `软件著作权申请资料` | 输出目录名称 |
| `SC_LINES_PER_PAGE` | `60` | 代码材料每页行数 |
| `SC_SPLIT_THRESHOLD` | `60` | 前 30 页 / 后 30 页分割阈值（总页数） |
| `SC_SKIP_PREVIEW` | `0` | 设为 `1` 跳过 DOCX 预览校验 |

## 项目结构

```text
software-copyright/
├── adapters/                    # 平台适配器
│   ├── codex/                   #   Codex 适配器
│   │   ├── SKILL.md             #     Codex Skill 入口
│   │   └── agents/
│   │       └── openai.yaml
│   ├── claude-code/             #   Claude Code 适配器
│   │   ├── CLAUDE.md            #     Claude Code 入口
│   │   └── install.md
│   ├── comate/                  #   Comate 适配器
│   │   └── SKILL.md             #     Comate Skill 入口
│   ├── trae/                    #   Trae 适配器
│   │   └── SKILL.md             #     Trae Skill 入口
│   ├── codebuddy/               #   CodeBuddy 适配器（腾讯）
│   │   └── SKILL.md
│   ├── qoder/                   #   通义灵码/Qoder 适配器（阿里）
│   │   └── SKILL.md
│   ├── marscode/                #   MarsCode 适配器（字节跳动）
│   │   └── SKILL.md
│   ├── cursor/                  #   Cursor 适配器
│   │   └── SKILL.md
│   ├── windsurf/                #   Windsurf 适配器（Codeium）
│   │   └── SKILL.md
│   ├── agents-skills/           #   CodeGeeX / Kwaipilot 共用适配器
│   │   └── SKILL.md
│   └── augment/                 #   Augment 适配器
│       └── SKILL.md
├── core/                        # 核心工作流（平台无关）
│   ├── scripts/                 #   Python 工作流脚本
│   │   ├── analyze_project.py
│   │   ├── build_docx_from_md.py
│   │   ├── capture_screenshots.py
│   │   ├── check_environment.py
│   │   ├── common.py
│   │   ├── confirm_stage.py
│   │   ├── extract_code_material.py
│   │   ├── generate_application_info.py
│   │   ├── generate_business_context.py
│   │   ├── generate_manual_draft.py
│   │   └── propose_code_selection.py
│   ├── references/              #   领域参考文档
│   │   ├── application_fields.md
│   │   ├── business_understanding_rules.md
│   │   ├── code_selection_rules.md
│   │   ├── copyright_material_rules.md
│   │   └── manual_structure.md
│   └── vendor/                  #   内置 DOCX 工具
│       └── docx-toolkit/
├── install/                     # 安装脚本
│   ├── install.py               #   跨平台安装器（自动检测）
│   ├── install.sh               #   Linux/macOS 安装入口
│   └── install.ps1              #   Windows 安装入口
├── tests/                       # 测试
├── docs/                        # 文档
│   ├── quick-start.md
│   ├── platform-guide.md
│   ├── workflow.md
│   └── faq.md
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── Makefile
├── README.md
└── README.en.md
```

## 与原项目对比

| 特性 | SoftwareCopyright-Skill (原项目) | software-copyright (本项目) |
| --- | --- | --- |
| 平台支持 | 仅 Codex | Codex + Claude Code + Comate + Trae + CodeBuddy + Qoder + MarsCode + Cursor + Windsurf + CodeGeeX + Kwaipilot + Augment |
| 架构 | 单体 `software-copyright-materials/` | `core/` + `adapters/` 分离 |
| 安装方式 | 手动复制 | 一键 `install.py` 自动检测部署 |
| 脚本路径 | `scripts/` | `core/scripts/` |
| 适配器 | 无独立适配器 | 每个平台独立适配器 |
| DOCX 工具 | `vendor/docx-toolkit` | `core/vendor/docx-toolkit` |
| 安装脚本 | 无 | `install/install.py` + `.sh` + `.ps1` |
| 可扩展性 | 添加平台需修改主仓库 | 只需新增 `adapters/<platform>/` |
| 测试 | 无 | `tests/` 目录 |

## 隐私与安全

<!-- 强调本地运行、数据可控的原则 -->

- **本地运行**：所有脚本在本地执行，不上传任何代码或数据到外部服务器
- **真实代码**：代码材料只从本地项目抽取，AI 不编造源码
- **人工门禁**：7 道强制确认点，关键信息必须用户确认后才会继续
- **数据可控**：生成材料默认保存在当前项目目录，可随时自行删除或修改

## 详细文档

- [5 分钟快速上手](docs/quick-start.md)
- [平台安装指南](docs/platform-guide.md)
- [工作流详解](docs/workflow.md)
- [常见问题](docs/faq.md)

## 参与贡献

欢迎参与本项目！详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

你可以通过以下方式贡献：

- 提交 [Issue](https://github.com/zsszhp/SoftCopy/issues) 报告问题或建议新功能
- 提交 [Pull Request](https://github.com/zsszhp/SoftCopy/pulls) 修复问题或改进代码

## 致谢

- [SoftwareCopyright-Skill](https://github.com/Fokkyp/SoftwareCopyright-Skill) — 本项目的前身，提供了核心工作流和领域参考
- 所有贡献者和测试用户

## 免责声明

本工具生成的申请资料仅供参考和辅助整理，不构成法律意见。开发者应自行核对生成内容是否符合实际项目情况和版权登记机构的最新要求。本工具不对因使用生成材料导致的任何损失承担责任。

## 开源协议

本项目采用 [MIT License](LICENSE) 开源。

---

<p align="left"><sub>友情链接：<a href="https://linux.do/">Linux Do 社区</a> · <a href="https://www.v2ex.com/">V2EX</a></sub></p>
