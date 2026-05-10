# 工作流详解

software-copyright 的核心工作流包含 11 个步骤，配合 7 道强制人工门禁，确保生成的软著申请资料准确、可追溯、可审阅。

## 总览

```text
用户触发
  │
  ▼
┌─────────────────────────────────────────────────────────────────┐
│ 1. 环境检查 ──── 门禁: environment                              │
│    check_environment.py → 环境检查.md / .json                    │
├─────────────────────────────────────────────────────────────────┤
│ 2. 定位项目 ──── 门禁: project (多候选时)                       │
│    扫描当前目录，找到项目根目录                                    │
├─────────────────────────────────────────────────────────────────┤
│ 3. 分析项目                                                     │
│    analyze_project.py → analysis/project.json                    │
│    识别框架、语言、路由、页面、组件、源码行数                       │
├─────────────────────────────────────────────────────────────────┤
│ 4. 业务理解 ──── 门禁: business                                 │
│    generate_business_context.py → 业务理解证据 + 业务理解.md/json │
│    模型研判行业、功能、用户、申请口径                               │
├─────────────────────────────────────────────────────────────────┤
│ 5. 确认申请表字段 ──── 门禁: application-fields                 │
│    用户补全软件名称、版本号、著作权人、环境等                       │
├─────────────────────────────────────────────────────────────────┤
│ 6. 代码文件选择 ──── 门禁: code-selection                       │
│    propose_code_selection.py → 候选清单.md / 选择.json           │
│    模型选择代码文件，用户确认                                      │
├─────────────────────────────────────────────────────────────────┤
│ 7. 生成 Markdown 草稿                                           │
│    extract_code_material.py → 代码-前30页.md / 后30页.md         │
│    generate_application_info.py → 申请表信息.md                   │
│    generate_manual_draft.py → 操作手册.md + 自检记录              │
├─────────────────────────────────────────────────────────────────┤
│ 8. 截图 ──── 门禁: screenshot-method                            │
│    capture_screenshots.py → 截图/截图清单.json                   │
│    用户选择截图方式（MCP / Computer Use / 手动 / 跳过）            │
├─────────────────────────────────────────────────────────────────┤
│ 9. 用户确认 Markdown ──── 门禁: markdown                        │
│    整体确认所有草稿内容                                           │
├─────────────────────────────────────────────────────────────────┤
│ 10. 生成正式 Word/TXT                                           │
│     build_docx_from_md.py → 正式资料/*.docx + 申请表信息.txt      │
├─────────────────────────────────────────────────────────────────┤
│ 11. 三轮验证                                                    │
│     文件完整性 → 代码真实性 → 业务真实性 → 一致性和格式             │
└─────────────────────────────────────────────────────────────────┘
  │
  ▼
最终材料输出到 软件著作权申请资料/正式资料/
```

## 数据流

```text
项目源码
  │
  ├──▶ analyze_project.py ──▶ analysis/project.json
  │                              │
  │                              ├──▶ generate_business_context.py ──▶ 草稿/业务理解.json
  │                              │                                        │
  │                              │                                        ├──▶ generate_application_info.py ──▶ 草稿/申请表信息.md
  │                              │                                        │
  │                              │                                        └──▶ generate_manual_draft.py ──▶ 草稿/操作手册.md
  │                              │
  │                              └──▶ propose_code_selection.py ──▶ 草稿/代码文件选择.json
  │                                                                  │
  │                                  extract_code_material.py ◄──────┘
  │                                        │
  │                                        ├──▶ 草稿/代码-前30页.md
  │                                        ├──▶ 草稿/代码-后30页.md
  │                                        └──▶ 草稿/代码提取清单.json
  │
  └──▶ build_docx_from_md.py ──▶ 正式资料/
                                    ├── 申请表信息.txt
                                    ├── <软件名称>_操作手册.docx
                                    ├── <软件名称>-代码(前30页).docx
                                    ├── <软件名称>-代码(后30页).docx
                                    └── 生成报告.md
```

## 各步骤详解

### 步骤 1：启动环境检查

**目的：** 检测当前环境的 DOCX 生成能力，确保后续流程能正常执行。

**调用的脚本：**

```bash
python3 core/scripts/check_environment.py --out-dir 软件著作权申请资料
```

**输出文件：**

- `软件著作权申请资料/环境检查.md` -- 人类可读的环境检查报告
- `软件著作权申请资料/环境检查.json` -- 机器可读的环境状态数据

**检测内容：**

- Markdown 草稿生成能力（始终可用）
- 申请表 TXT 生成能力（始终可用）
- 基础 DOCX 生成能力
- python-docx 模块是否可用
- pandoc 是否可用
- .NET SDK 是否可用
- 内置 docx-toolkit 的完整 OpenXML 环境是否就绪

**门禁：** 如果完整 DOCX 环境缺失，必须停止，等待用户选择：
1. 安装完整 DOCX 环境
2. 使用基础 DOCX 兜底继续

用户选择后，通过 `confirm_stage.py --stage environment` 记录门禁。

---

### 步骤 2：定位项目

**目的：** 在当前工作目录中找到需要生成软著资料的项目根目录。

**规则：**
- 自动排除：`node_modules`、`.git`、`dist`、`build`、输出目录、隐藏目录
- 只有一个候选时直接使用
- 有多个候选时停止并让用户选择

**门禁：** `project` -- 多个候选项目时用户必须指定。

---

### 步骤 3：分析项目

**目的：** 自动分析项目结构、技术栈和功能特征。

**调用的脚本：**

```bash
python3 core/scripts/analyze_project.py \
  --project <项目目录> \
  --out 软件著作权申请资料/analysis/project.json
```

**输出文件：**

- `软件著作权申请资料/analysis/project.json`

**分析内容：**

- `package.json` 信息、脚本命令、依赖列表
- 前端框架识别（Vue、React、Next.js、Nuxt、Svelte、Astro、Angular 等）
- 编程语言推断
- 入口文件、路由文件、页面文件、组件文件的分类
- 源码文件数量和总行数
- 软件名称候选（从 package.json 或目录名推断）
- 主要功能候选（从路由和页面名称推断）
- 运行命令候选

---

### 步骤 4：形成业务理解

**目的：** 在写申请表和操作手册前，先理解软件的业务定位、行业和用户。

**分两阶段执行：**

**阶段一：收集项目证据**

```bash
python3 core/scripts/generate_business_context.py \
  --project <项目目录> \
  --analysis 软件著作权申请资料/analysis/project.json \
  --software-name "<软件全称>" \
  --out-dir 软件著作权申请资料/草稿
```

输出：
- `草稿/业务理解证据.md` -- 项目文档摘要、代码证据
- `草稿/业务理解证据.json` -- 机器可读证据数据
- `草稿/业务理解模型稿模板.json` -- 供模型填写的模板

**阶段二：模型研判**

AI 模型阅读项目证据和源码后，自行判断行业、功能、目标用户、操作手册结构等，生成业务理解模型稿 JSON，再调用：

```bash
python3 core/scripts/generate_business_context.py \
  --project <项目目录> \
  --analysis 软件著作权申请资料/analysis/project.json \
  --software-name "<软件全称>" \
  --out-dir 软件著作权申请资料/草稿 \
  --model-context <模型生成的JSON>
```

输出：
- `草稿/业务理解.md` -- 人类可读的业务理解
- `草稿/业务理解.json` -- 机器可读的业务理解数据

**门禁：** `business` -- 用户必须确认行业、目标用户、核心功能和申请口径后才能继续。

---

### 步骤 5：引导用户确认申请表字段

**目的：** 让用户确认或填写软件著作权申请表所需的关键字段。

**需要确认的字段：**

- 软件全称、版本号
- 著作权人、开发完成日期、首次发表日期
- 开发硬件环境、运行硬件环境
- 开发操作系统、运行平台/操作系统
- 开发工具（IDE 名称）
- 运行支撑环境/支持软件
- 软件分类、软件技术特点选项

项目可推断的字段会给出建议值（如从 package.json 推断软件名称），硬件/系统环境必须用户确认或填写。

**门禁：** `application-fields` -- 在步骤 7 生成 `草稿/申请表信息.md` 后记录。

---

### 步骤 6：确认代码文件选择

**目的：** 让用户确认要从项目中抽取哪些源码文件作为代码材料。

**调用的脚本：**

```bash
python3 core/scripts/propose_code_selection.py \
  --project <项目目录> \
  --analysis 软件著作权申请资料/analysis/project.json \
  --out-dir 软件著作权申请资料/草稿
```

**输出文件：**

- `草稿/代码文件候选清单.md` -- 供用户查看的候选说明
- `草稿/代码文件选择.json` -- 可编辑的选择文件

**选择规则：**

- 脚本只列候选，不默认选择文件
- 模型根据业务理解判断哪些源码最能体现软件功能，标记 `selected: true`
- 用户确认或修改选择后记录门禁
- 优先选择前端入口、页面、核心组件、业务交互等代码
- 不足 60 页时从后端、配置等补充

**门禁：** `code-selection` -- 用户确认或修改代码选择后记录。

---

### 步骤 7：生成 Markdown 草稿

**目的：** 生成代码材料、申请表信息和操作手册的 Markdown 草稿。

**调用的脚本（按顺序）：**

1. 代码材料抽取：

```bash
python3 core/scripts/extract_code_material.py \
  --project <项目目录> \
  --selection 软件著作权申请资料/草稿/代码文件选择.json \
  --software-name "<软件全称>" \
  --version "<版本号>" \
  --out-dir 软件著作权申请资料/草稿
```

2. 申请表信息生成：

```bash
python3 core/scripts/generate_application_info.py \
  --analysis 软件著作权申请资料/analysis/project.json \
  --code-manifest 软件著作权申请资料/草稿/代码提取清单.json \
  --business-context 软件著作权申请资料/草稿/业务理解.json \
  --software-name "<软件全称>" \
  --version "<版本号>" \
  --out-dir 软件著作权申请资料/草稿
```

3. 操作手册生成：

```bash
python3 core/scripts/generate_manual_draft.py \
  --analysis 软件著作权申请资料/analysis/project.json \
  --business-context 软件著作权申请资料/草稿/业务理解.json \
  --software-name "<软件全称>" \
  --version "<版本号>" \
  --out-dir 软件著作权申请资料/草稿
```

**输出文件：**

- `草稿/代码-前30页.md` 和 `草稿/代码-后30页.md`（总页数 >= 60 时）
- 或 `草稿/代码-全部.md`（总页数 < 60 时）
- `草稿/代码提取清单.md` 和 `代码提取清单.json`
- `草稿/申请表信息.md`
- `草稿/操作手册.md`
- `草稿/操作手册自检记录.md` 和 `自检记录.json`

**代码分页规则：**

- 每页 60 行，紧凑固定行距
- 总页数 >= 60：生成前 30 页 + 后 30 页
- 总页数 < 60 且候选源码已用尽：生成全部代码
- 总页数 < 60 但候选还有余量：停止，要求用户补充选择

**操作手册自检：**

脚本自动进行多轮自检：
- 第 1 轮：初稿生成，检查章节完整性和截图预留
- 第 2 轮：按项目流程扩写模块说明
- 第 3 轮：去除制式表达和 AI 味
- 后续轮次：继续修正直到问题清零

---

### 步骤 8：选择并获取截图

**目的：** 为操作手册获取页面截图。

**门禁：** `screenshot-method` -- 用户必须选择截图方式：

1. **Chrome DevTools MCP**：自动截取浏览器中已打开的网页
2. **Computer Use**：通过桌面操作截图
3. **用户自行截图**：用户手动放入 `用户截图/` 目录
4. **跳过**：不截图，保留截图预留位置

**调用的脚本（用户选择手动截图时）：**

```bash
python3 core/scripts/capture_screenshots.py \
  --manual-dir 软件著作权申请资料/用户截图 \
  --out-dir 软件著作权申请资料/截图
```

**输出文件：**

- `软件著作权申请资料/截图/` -- 截图文件
- `软件著作权申请资料/截图/截图清单.json`

跳过截图时，操作手册中保留可见的截图预留文字。

---

### 步骤 9：用户确认 Markdown

**目的：** 用户整体确认所有 Markdown 草稿内容。

**确认重点：**

- 软件名称和版本号是否在所有文件中一致
- 申请表信息中是否有"待用户确认"的字段未补全
- 业务理解是否准确反映软件真实情况
- 代码材料是否只来自用户确认的文件
- 操作手册是否面向审核员、语言是否通顺
- 截图是否正确或预留位置是否清楚

**门禁：** `markdown` -- 用户确认后才能进入正式 Word 生成。

**调用的脚本：**

```bash
python3 core/scripts/confirm_stage.py \
  --workdir 软件著作权申请资料 \
  --stage markdown \
  --note "<用户确认内容>"
```

---

### 步骤 10：生成正式 Word/TXT

**目的：** 从确认后的 Markdown 草稿生成最终的 Word 文档和 TXT 文件。

**调用的脚本：**

```bash
python3 core/scripts/build_docx_from_md.py \
  --workdir 软件著作权申请资料 \
  --software-name "<软件全称>" \
  --version "<版本号>"
```

**输出文件：**

- `正式资料/申请表信息.txt`
- `正式资料/<软件全称>-代码(前30页).docx`（和后 30 页）
- `正式资料/<软件全称>_操作手册.docx`
- `正式资料/生成报告.md`

**重要规则：**

- 正式文件中的软件名称以 `草稿/申请表信息.md` 中的"软件全称"为准
- 代码 Word 页眉中的版本号以"版本号"字段为准
- 所有文字使用黑色字体，不生成蓝色超链接

---

### 步骤 11：三轮验证

**目的：** 验证生成的材料完整、真实、一致。

**验证维度：**

1. **文件完整性**：Word/TXT 是否存在且非空
2. **代码真实性**：抽样检查代码片段能否回溯到项目源码
3. **业务真实性**：申请表和操作手册内容能否回溯到业务理解
4. **一致性和格式**：软件名称、版本号、页数、截图引用是否一致

**可用验证命令：**

```bash
python3 -m py_compile core/scripts/*.py
bash core/vendor/docx-toolkit/scripts/docx_preview.sh <生成的docx>
```

---

## 门禁总结

| 门禁阶段 | 触发条件 | 用户动作 | 记录命令 |
| --- | --- | --- | --- |
| `environment` | DOCX 环境缺失 | 选择安装或兜底 | `confirm_stage.py --stage environment` |
| `project` | 多个候选项目 | 指定项目目录 | `confirm_stage.py --stage project` |
| `business` | 业务理解草稿生成 | 确认行业和功能 | `confirm_stage.py --stage business` |
| `application-fields` | 申请表草稿生成 | 补全并确认字段 | `confirm_stage.py --stage application-fields` |
| `code-selection` | 代码候选生成 | 确认代码选择 | `confirm_stage.py --stage code-selection` |
| `screenshot-method` | 操作手册草稿完成 | 选择截图方式 | `confirm_stage.py --stage screenshot-method` |
| `markdown` | 所有草稿完成 | 确认可生成 Word | `confirm_stage.py --stage markdown` |
