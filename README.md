# software-copyright - 跨平台软著申请资料生成工具

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Platforms](https://img.shields.io/badge/Platforms-Codex%20%7C%20Claude%20Code%20%7C%20Comate%20%7C%20Trae-green.svg)](docs/platform-guide.md)

**从真实项目自动生成中国软件著作权申请所需的全套材料（操作手册、代码材料、申请表信息）**

> **本项目完全免费。请不要相信任何使用本项目包装出来的付费服务。**

## 功能亮点

- **跨平台支持**：适配 Codex、Claude Code、Comate、Trae 四大 AI 编程助手，一套核心 + 多端适配器
- **只抽真实代码**：代码材料只来自开发者已有项目，禁止 AI 编造源码，适合对材料真实性敏感的开发者
- **7 道人工门禁**：环境确认、业务理解、申请表字段、代码选择、截图方式、Markdown 确认、最终验证，关键节点必须用户确认
- **自动项目分析**：自动识别框架、路由、页面、组件、入口文件，推断软件名称、功能候选和运行环境
- **多项目类型**：支持 Vue、React、Next.js、Nuxt、Svelte、Astro、Angular 等前端项目，也可处理 Python、Java 等后端项目
- **本地生成可控**：默认在当前项目目录生成材料，代码、文档和草稿都留在本地，不上传任何数据
- **一键安装部署**：提供 `install.py` 安装脚本，自动检测当前平台并部署对应适配器
- **开源 MIT 协议**：可自由使用、修改和分发

## 架构

```text
┌────────────────────────────────────────────────────────────┐
│                     AI Coding Assistant                     │
│  (Codex / Claude Code / Comate / Trae)                     │
└──────────────┬─────────────────────────────┬───────────────┘
               │                             │
    ┌──────────▼──────────┐     ┌───────────▼───────────┐
    │     adapters/        │     │       core/            │
    │  ┌──────────────┐   │     │  ┌──────────────────┐  │
    │  │ codex/       │   │     │  │ scripts/         │  │
    │  │ claude-code/ │   │     │  │  - analyze        │  │
    │  │ comate/      │◄──┼─────┼──┤  - extract        │  │
    │  │ trae/        │   │     │  │  - generate        │  │
    │  └──────────────┘   │     │  │  - build          │  │
    │  SKILL.md / CLAUDE.md    │  │  - confirm         │  │
    └─────────────────────┘     │  └──────────────────┘  │
                                │  references/            │
                                │  vendor/docx-toolkit    │
                                └─────────────────────────┘
```

**core/** 包含平台无关的工作流脚本、领域参考文档和 DOCX 生成工具。**adapters/** 包含各平台的入口文件（SKILL.md / CLAUDE.md），负责将通用工作流对接到特定 AI 编程助手。

## 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/Fokkyp/software-copyright.git
cd software-copyright
```

### 2. 安装到你的平台

```bash
# 自动检测平台并安装
python install/install.py

# 或指定平台
python install/install.py --platform codex
python install/install.py --platform claude-code
python install/install.py --platform comate
python install/install.py --platform trae
```

### 3. 使用

在 AI 编程助手中打开你的项目，输入：

```
帮我生成软著申请资料
```

## 支持平台

| 平台 | 安装方式 | 适配器目录 |
| --- | --- | --- |
| **Codex** (OpenAI) | `install.py --platform codex` 或手动复制到 `~/.codex/skills/software-copyright/` | `adapters/codex/` |
| **Claude Code** (Anthropic) | `install.py --platform claude-code` 或追加到 `CLAUDE.md` | `adapters/claude-code/` |
| **Comate** (Baidu) | `install.py --platform comate` 或复制到 `.comate/skills/software-copyright/` | `adapters/comate/` |
| **Trae** (ByteDance) | `install.py --platform trae` 或复制到 `.trae/skills/software-copyright/` | `adapters/trae/` |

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

## 配置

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
│   └── trae/                    #   Trae 适配器
│       └── SKILL.md             #     Trae Skill 入口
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
└── README.md
```

## 与原项目对比

| 特性 | SoftwareCopyright-Skill (原项目) | software-copyright (本项目) |
| --- | --- | --- |
| 平台支持 | 仅 Codex | Codex + Claude Code + Comate + Trae |
| 架构 | 单体 `software-copyright-materials/` | `core/` + `adapters/` 分离 |
| 安装方式 | 手动复制 | 一键 `install.py` 自动检测部署 |
| 脚本路径 | `scripts/` | `core/scripts/` |
| 适配器 | 无独立适配器 | 每个平台独立适配器 |
| DOCX 工具 | `vendor/docx-toolkit` | `core/vendor/docx-toolkit` |
| 安装脚本 | 无 | `install/install.py` + `.sh` + `.ps1` |
| 可扩展性 | 添加平台需修改主仓库 | 只需新增 `adapters/<platform>/` |
| 测试 | 无 | `tests/` 目录 |

## 详细文档

- [5 分钟快速上手](docs/quick-start.md)
- [平台安装指南](docs/platform-guide.md)
- [工作流详解](docs/workflow.md)
- [常见问题](docs/faq.md)

## 官网填报

- 中国版权保护中心：https://www.ccopyright.com.cn/
- 著作权登记系统：https://register.ccopyright.com.cn/login.html
- 法规依据：《计算机软件著作权登记办法》：https://www.gov.cn/zhengce/2002-02/20/content_5724627.htm

## 参与贡献

欢迎参与本项目！详见 [CONTRIBUTING.md](CONTRIBUTING.md)。

## 免责声明

本工具生成的申请资料仅供参考和辅助整理，不构成法律意见。开发者应自行核对生成内容是否符合实际项目情况和版权登记机构的最新要求。本工具不对因使用生成材料导致的任何损失承担责任。

## 开源协议

本项目采用 [MIT License](LICENSE) 开源。
