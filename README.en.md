<!-- 
  README.en.md - software-copyright English Documentation
  Project: software-copyright - Cross-platform Software Copyright Application Materials Generator
  Repository: https://github.com/zsszhp/SoftCopy
  Note: This is the English version. For Chinese, see README.md
-->

[简体中文](README.md)

# software-copyright - Cross-platform Software Copyright Materials Generator

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Platforms](https://img.shields.io/badge/Platforms-12%20AI%20Assistants-green.svg)](docs/platform-guide.md)

**Automatically generate a complete set of Chinese software copyright application materials (operation manual, code materials, application form info) from a real software project**

> **This project is completely free. Do not trust any paid services repackaged from this project.**

---

## Table of Contents

- [Features](#features)
- [Why This Tool](#why-this-tool)
- [Architecture](#architecture)
- [Quick Start](#quick-start)
- [Demo Screenshots](#demo-screenshots)
- [Supported Platforms](#supported-platforms)
- [Requirements](#requirements)
- [Workflow Overview](#workflow-overview)
- [Code Material Explanation](#code-material-explanation)
- [How to Use Generated Files](#how-to-use-generated-files)
- [Official Registration and Submission](#official-registration-and-submission)
- [Configuration](#configuration)
- [Project Structure](#project-structure)
- [Comparison with Original Project](#comparison-with-original-project)
- [Privacy and Security](#privacy-and-security)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [Acknowledgements](#acknowledgements)
- [Disclaimer](#disclaimer)
- [License](#license)

---

## Features

- **Cross-platform support**: Adapts to Codex, Claude Code, Comate, Trae, CodeBuddy, Qoder, MarsCode, Cursor, Windsurf, CodeGeeX, Kwaipilot, and Augment — 12 AI coding assistants, one core engine with multiple platform adapters
- **Real code only**: Code materials are extracted solely from the developer's existing project. AI-fabricated source code is strictly prohibited — suitable for developers who care about material authenticity
- **7 mandatory human gates**: Environment confirmation, business understanding, application form fields, code selection, screenshot method, Markdown confirmation, and final verification — critical checkpoints require user approval
- **Automatic project analysis**: Identifies frameworks, routes, pages, components, and entry files; infers software name, feature candidates, and runtime environment
- **Multiple project types**: Supports Vue, React, Next.js, Nuxt, Svelte, Astro, Angular frontend projects, as well as Python, Java, and other backend projects
- **Local generation, full control**: Materials are generated in the current project directory by default. Code, documents, and drafts all stay local — no data is uploaded
- **One-click installation**: Provides `install.py` that auto-detects the current platform and deploys the corresponding adapter
- **Open source MIT License**: Free to use, modify, and distribute

## Why This Tool

Software copyright registration itself is not complicated — the real hassle is preparing the materials: getting the application form fields right, making the operation manual look proper, extracting source code according to the rules, and keeping the software name, version number, and page count consistent. Many developers end up paying for document preparation services, but what they pay for is often just document formatting.

The goal of this tool is straightforward:

- **No more paying extra for copyright material preparation** — From project analysis, business understanding, application form info, operation manual to code materials — run through the entire workflow in one go, no more relying on external preparation services
- **No need to hand code to external vendors** — All scripts run locally. Code, documents, and drafts stay on your machine — no need to share project source code and product details with third parties
- **Human confirmation at every critical step** — 7 mandatory human gates ensure business scope, application form fields, code selection, and final drafts all pause for your confirmation, reducing the risk of incorrect materials

## Architecture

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
    │  └──────────────┘   │
    └─────────────────────┘
```

**core/** contains platform-independent workflow scripts, domain reference documents, and the DOCX generation toolkit. **adapters/** contains platform-specific entry files (SKILL.md / CLAUDE.md) that integrate the generic workflow with a particular AI coding assistant.

## Quick Start

### 1. Clone the Repository

**Using Git (recommended):**

```bash
git clone https://github.com/zsszhp/SoftCopy.git
cd SoftCopy
```

**Without Git:**

Go to the GitHub repository page at [https://github.com/zsszhp/SoftCopy](https://github.com/zsszhp/SoftCopy), click the green `Code` button, then click `Download ZIP`. Extract the downloaded file and enter the extracted directory.

After entering the directory, you should see `core/` and `adapters/` folders.

### 2. Install for Your Platform

```bash
# Auto-detect platform and install (recommended)
python install/install.py

# Or specify a platform
python install/install.py --platform codex         # Codex (OpenAI)
python install/install.py --platform claude-code    # Claude Code (Anthropic)
python install/install.py --platform comate         # Comate (Baidu)
python install/install.py --platform trae           # Trae (ByteDance)
python install/install.py --platform codebuddy      # CodeBuddy (Tencent)
python install/install.py --platform qoder          # Qoder / 通义灵码 (Alibaba)
python install/install.py --platform marscode       # MarsCode / 豆包 (ByteDance)
python install/install.py --platform cursor         # Cursor
python install/install.py --platform windsurf       # Windsurf (Codeium)
python install/install.py --platform codegeex       # CodeGeeX (Zhipu AI)
python install/install.py --platform kwaipilot      # Kwaipilot (Kuaishou)
python install/install.py --platform augment        # Augment
```

Windows users can also use PowerShell:

```powershell
.\install\install.ps1 -Platform codex
```

Linux/macOS users can also use Shell:

```bash
bash install/install.sh --platform codex
```

### 3. Use

Open your project in the AI coding assistant and enter:

```
帮我生成软著申请资料
```

The AI will guide you through confirming key information and generate `软件著作权申请资料/` in the current project directory.

## Demo Screenshots

> Screenshots are being prepared. You can refer to the original project [SoftwareCopyright-Skill](https://github.com/Fokkyp/SoftwareCopyright-Skill) for demo screenshots of the workflow interface.

## Supported Platforms

| Platform | Installation Method | Adapter Directory |
| --- | --- | --- |
| **Codex** (OpenAI) | `install.py --platform codex` or manually copy to `~/.codex/skills/software-copyright/` | `adapters/codex/` |
| **Claude Code** (Anthropic) | `install.py --platform claude-code` or append to `CLAUDE.md` | `adapters/claude-code/` |
| **Comate** (Baidu) | `install.py --platform comate` or copy to `.comate/skills/software-copyright/` | `adapters/comate/` |
| **Trae** (ByteDance) | `install.py --platform trae` or copy to `.trae/skills/software-copyright/` | `adapters/trae/` |
| **CodeBuddy** (Tencent) | `install.py --platform codebuddy` or copy to `~/.codebuddy/skills/software-copyright/` | `adapters/codebuddy/` |
| **Qoder / 通义灵码** (Alibaba) | `install.py --platform qoder` or copy to `.agents/skills/software-copyright/` | `adapters/qoder/` |
| **MarsCode / 豆包** (ByteDance) | `install.py --platform marscode` or copy to `.marscode/skills/software-copyright/` | `adapters/marscode/` |
| **Cursor** (Cursor Inc.) | `install.py --platform cursor` or copy to `.cursor/skills/software-copyright/` | `adapters/cursor/` |
| **Windsurf** (Codeium) | `install.py --platform windsurf` or copy to `~/.codeium/windsurf/skills/software-copyright/` | `adapters/windsurf/` |
| **CodeGeeX** (Zhipu AI) | `install.py --platform codegeex` or copy to `.agents/skills/software-copyright/` | `adapters/agents-skills/` |
| **Kwaipilot** (Kuaishou) | `install.py --platform kwaipilot` or copy to `.agents/skills/software-copyright/` | `adapters/agents-skills/` |
| **Augment** (Augment Code) | `install.py --platform augment` or copy to `.augment/skills/software-copyright/` | `adapters/augment/` |

For detailed installation instructions, see the [Platform Installation Guide](docs/platform-guide.md).

## Requirements

### Required

- **Python 3.8+**: Workflow scripts depend on Python
- **Project source code**: Code materials must be extracted from a real project

### Optional

- **python-docx**: More robust DOCX generation (`pip install python-docx`)
- **pandoc**: DOCX preview and fallback conversion
- **.NET SDK**: Full DOCX OpenXML environment and validation capabilities
- **Chrome DevTools MCP**: Automatic web page screenshots
- **Computer Use**: Desktop application screenshots

## Workflow Overview

1. **Environment Check** — Detect DOCX generation capabilities; user confirms environment
2. **Locate Project** — Scan current directory to find the project root
3. **Analyze Project** — Identify framework, language, routes, pages, components
4. **Business Understanding** — Collect project evidence; model infers industry and features; user confirms
5. **Confirm Application Form Fields** — Software name, version, copyright holder, environment, etc.; user confirms
6. **Code File Selection** — Generate candidate list; model selects; user confirms
7. **Generate Markdown Drafts** — Code materials, application form info, operation manual
8. **Screenshots** — User selects screenshot method; capture or skip
9. **User Confirms Markdown** — Overall confirmation of all draft content
10. **Generate Final Word/TXT** — DOCX operation manual, code materials, application form TXT
11. **Three-round Verification** — File completeness, code authenticity, business authenticity, consistency

For detailed workflow description, see [Workflow Details](docs/workflow.md).

## Code Material Explanation

According to software copyright application material requirements, code identification materials should come from the software itself. This tool does not generate project code through AI, nor does it fabricate non-existent source code content.

The purpose of this tool is to help developers understand the business from their existing project, select code files, extract front and back code materials, and organize them into easily editable and submittable document formats. Developers should verify before submission that:

- Code materials come from the real project
- The software name and version number are consistent with the application form
- The code page count meets the identification material requirements

## How to Use Generated Files

After the workflow completes, the following will be generated in the current project directory:

```text
软件著作权申请资料/
├── 草稿/                          # Reviewable Markdown intermediate files
│   ├── 业务理解.md
│   ├── 申请表信息.md
│   ├── 操作手册.md
│   ├── 代码-前30页.md
│   ├── 代码-后30页.md
│   └── ...
├── analysis/                      # Project analysis data
│   └── project.json
└── 正式资料/                       # Final submission materials
    ├── 申请表信息.txt              # Form-filling aid for the official website
    ├── <SoftwareName>_OperationManual.docx
    ├── <SoftwareName>-Code(First30Pages).docx
    ├── <SoftwareName>-Code(Last30Pages).docx
    └── 生成报告.md
```

### File Purposes

- **`申请表信息.txt`**: A form-filling aid designed to help you fill out the application form on the official website — **it is not an application material to be uploaded directly**. Open it and copy the software name, version number, development environment, etc. into the corresponding fields on the official website.
- **`操作手册.docx`** (Operation Manual): A local editable draft, convenient for further modification in Word, WPS, or Pages.
- **`代码(前30页).docx`** / **`代码(后30页).docx`** (Code - First/Last 30 Pages): Code materials extracted from real project source code.
- **When total is less than 60 pages**: Generates `代码-全部.docx` (Code - All), without splitting into first/last.

### Before Submission: DOCX to PDF

The China Copyright Protection Center requires application materials to be uploaded in PDF format. Conversion methods:

**Method 1: Word / WPS Save As**

Open the DOCX file, select "Save As" or "Export", and choose PDF format.

**Method 2: LibreOffice Command Line**

```bash
libreoffice --headless --convert-to pdf <filename>.docx
```

**Method 3: pandoc + LaTeX**

```bash
pandoc <filename>.docx -o <filename>.pdf
```

Files that typically need to be converted to PDF:

- `操作手册.docx` (Operation Manual)
- `代码(前30页).docx` (Code - First 30 Pages) and `代码(后30页).docx` (Code - Last 30 Pages)
- All code materials when total is less than 60 pages

Applicant identity documents, ownership certificates, commission materials, and other documents should be prepared and uploaded separately as required by the official website.

## Official Registration and Submission

### Official Portals

- China Copyright Protection Center: https://www.ccopyright.com.cn/
- Copyright Registration System: https://register.ccopyright.com.cn/login.html
- Legal basis: *Measures for Computer Software Copyright Registration*: https://www.gov.cn/zhengce/2002-02/20/content_5724627.htm

Official pages may change. When filling out the application, refer to the current official pages.

### Application Process

1. Open the China Copyright Protection Center website and enter the copyright registration system
2. Register or log in to your account, and complete real-name authentication as prompted
3. Navigate to software copyright services and select "Computer Software Copyright Registration Application"
4. Fill out the application form online. You can open the generated `正式资料/申请表信息.txt` and copy the software name, version number, development completion date, development environment, runtime environment, functional description, etc. into the corresponding fields on the official website
5. Upload application materials. Upload PDF files and other supporting documents as required by the official website
6. Verify the information is correct, submit the application, and follow the official website prompts to check acceptance, corrections, or registration results

## Configuration

You can adjust behavior through environment variables:

| Environment Variable | Default | Description |
| --- | --- | --- |
| `SC_OUTPUT_DIR` | `软件著作权申请资料` | Output directory name |
| `SC_LINES_PER_PAGE` | `60` | Lines per page for code materials |
| `SC_SPLIT_THRESHOLD` | `60` | First 30 pages / last 30 pages split threshold (total pages) |
| `SC_SKIP_PREVIEW` | `0` | Set to `1` to skip DOCX preview validation |

## Project Structure

```text
software-copyright/
├── adapters/                    # Platform adapters
│   ├── codex/                   #   Codex adapter
│   │   ├── SKILL.md             #     Codex Skill entry point
│   │   └── agents/
│   │       └── openai.yaml
│   ├── claude-code/             #   Claude Code adapter
│   │   ├── CLAUDE.md            #     Claude Code entry point
│   │   └── install.md
│   ├── comate/                  #   Comate adapter
│   │   └── SKILL.md             #     Comate Skill entry point
│   ├── codebuddy/               #   CodeBuddy adapter (Tencent)
│   │   └── SKILL.md
│   ├── qoder/                   #   Qoder / 通义灵码 adapter (Alibaba)
│   │   └── SKILL.md
│   ├── marscode/                #   MarsCode adapter (ByteDance)
│   │   └── SKILL.md
│   ├── cursor/                  #   Cursor adapter
│   │   └── SKILL.md
│   ├── windsurf/                #   Windsurf adapter (Codeium)
│   │   └── SKILL.md
│   ├── agents-skills/           #   CodeGeeX / Kwaipilot shared adapter
│   │   └── SKILL.md
│   └── augment/                 #   Augment adapter
│       └── SKILL.md
├── core/                        # Core workflow (platform-independent)
│   ├── scripts/                 #   Python workflow scripts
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
│   ├── references/              #   Domain reference documents
│   │   ├── application_fields.md
│   │   ├── business_understanding_rules.md
│   │   ├── code_selection_rules.md
│   │   ├── copyright_material_rules.md
│   │   └── manual_structure.md
│   └── vendor/                  #   Bundled DOCX toolkit
│       └── docx-toolkit/
├── install/                     # Installation scripts
│   ├── install.py               #   Cross-platform installer (auto-detect)
│   ├── install.sh               #   Linux/macOS installation entry
│   └── install.ps1              #   Windows installation entry
├── tests/                       # Tests
├── docs/                        # Documentation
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

## Comparison with Original Project

| Feature | SoftwareCopyright-Skill (Original) | software-copyright (This Project) |
| --- | --- | --- |
| Platform support | Codex only | Codex + Claude Code + Comate + Trae + CodeBuddy + Qoder + MarsCode + Cursor + Windsurf + CodeGeeX + Kwaipilot + Augment |
| Architecture | Monolithic `software-copyright-materials/` | `core/` + `adapters/` separation |
| Installation | Manual copy | One-click `install.py` auto-detection |
| Script paths | `scripts/` | `core/scripts/` |
| Adapters | No independent adapters | Per-platform independent adapters |
| DOCX toolkit | `vendor/docx-toolkit` | `core/vendor/docx-toolkit` |
| Install scripts | None | `install/install.py` + `.sh` + `.ps1` |
| Extensibility | Modify main repo to add platforms | Just add `adapters/<platform>/` |
| Tests | None | `tests/` directory |

## Privacy and Security

- **Local execution**: All scripts run locally — no code or data is uploaded to external servers
- **Real code only**: Code materials are extracted solely from local projects; AI does not fabricate source code
- **Human gates**: 7 mandatory confirmation checkpoints — critical information must be approved by the user before proceeding
- **Data control**: Generated materials are saved in the current project directory by default and can be deleted or modified at any time

## Documentation

- [5-Minute Quick Start](docs/quick-start.md)
- [Platform Installation Guide](docs/platform-guide.md)
- [Workflow Details](docs/workflow.md)
- [FAQ](docs/faq.md)

## Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md) for details.

You can contribute by:

- Submitting an [Issue](https://github.com/zsszhp/SoftCopy/issues) to report problems or suggest new features
- Submitting a [Pull Request](https://github.com/zsszhp/SoftCopy/pulls) to fix issues or improve code

## Acknowledgements

- [SoftwareCopyright-Skill](https://github.com/Fokkyp/SoftwareCopyright-Skill) — The predecessor of this project, providing the core workflow and domain references
- All contributors and testers

## Disclaimer

The application materials generated by this tool are for reference and document preparation purposes only and do not constitute legal advice. Developers should independently verify that the generated content matches their actual project situation and the latest requirements of the copyright registration authority. This tool assumes no liability for any losses resulting from the use of generated materials.

## License

This project is licensed under the [MIT License](LICENSE).

---

<p align="left"><sub>Friend links: <a href="https://linux.do/">Linux Do</a> · <a href="https://www.v2ex.com/">V2EX</a></sub></p>
