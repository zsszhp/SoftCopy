# 常见问题

## 安装和环境

### Windows 上提示 "python3 not found"

Windows 上 Python 通常以 `python` 命令安装，而非 `python3`。所有脚本中的 `python3` 在 Windows 上应替换为 `python`：

```bash
# Linux/macOS
python3 core/scripts/check_environment.py --out-dir 软件著作权申请资料

# Windows
python core/scripts/check_environment.py --out-dir 软件著作权申请资料
```

安装脚本（`install.py`）已自动处理此差异，无需手动修改。

### 建议 "pip install python-docx"

虽然不安装 python-docx 也能运行（会使用基础 OOXML 兜底方案），但安装后生成的 DOCX 文件格式更规范、排版更好：

```bash
pip install python-docx
```

安装 python-docx 后，环境检查会显示 `python-docx: 可用`，DOCX 生成模式从 `basic-ooxml` 升级为 `python-docx`。

### 如何安装 .NET SDK？

.NET SDK 用于完整 DOCX OpenXML 环境和校验能力。如果没有 .NET SDK，基础 DOCX 生成仍然可用。

安装方式：

```bash
# macOS
brew install dotnet-sdk

# Ubuntu/Debian
sudo apt-get install dotnet-sdk-8.0

# Windows
# 从 https://dotnet.microsoft.com/download 下载安装
```

安装后重新运行环境检查，应显示 `.NET SDK: 可用`。

## 项目类型

### 如何处理非 Node.js 项目（Python、Java 等）？

software-copyright 默认优先分析前端项目，但也能处理后端项目：

- **Python 项目**：脚本会检测 `pyproject.toml`、`requirements.txt`，识别 Python 依赖
- **Java 项目**：会识别 `.java`、`.kt` 文件
- **Go 项目**：会识别 `.go` 文件
- **混合项目**：前后端代码都会被纳入候选清单

代码分页时，前端代码优先排在前面，后端代码作为补充。

如果你的项目是纯后端项目（没有 `package.json`），需要手动提供更多业务信息，比如在业务理解阶段补充软件名称和功能描述。

### 我的项目代码不足 60 页怎么办？

代码不足 60 页时，按以下规则处理：

1. 如果候选清单中还有未选的源码文件，会提示你在 `代码文件选择.json` 中继续选择补充
2. 如果所有候选源码都已用尽但仍不足 60 页，生成全部代码材料（`代码-全部.md`），不再分为前 30 页和后 30 页
3. 提交时将全部代码材料作为鉴别材料上传

不足 60 页的代码材料在软著申请中是允许的，按"全部源程序"提交即可。

## 配置

### 如何自定义输出目录？

默认输出目录为当前项目下的 `软件著作权申请资料/`。

方法一：通过环境变量修改目录名：

```bash
export SC_OUTPUT_DIR=我的软著材料
python3 core/scripts/check_environment.py --out-dir $SC_OUTPUT_DIR
```

方法二：脚本参数 `--out-dir` 可以直接指定：

```bash
python3 core/scripts/check_environment.py --out-dir 自定义目录
```

注意：所有后续脚本的 `--out-dir` 或 `--workdir` 参数需要保持一致。

### 如何调整代码每页行数？

默认每页 60 行。可以通过 `--lines-per-page` 参数调整：

```bash
python3 core/scripts/extract_code_material.py \
  --project <项目目录> \
  --lines-per-page 50 \
  ...
```

或通过环境变量 `SC_LINES_PER_PAGE` 全局设置。

## 提交和格式

### 如何将 DOCX 转换为 PDF 用于提交？

中国版权保护中心要求上传 PDF 格式的申请材料。转换方法：

**方法一：Word/WPS 另存为**

打开 DOCX 文件，选择"另存为"或"导出"，格式选 PDF。

**方法二：LibreOffice 命令行**

```bash
libreoffice --headless --convert-to pdf <文件名>.docx
```

**方法三：pandoc + LaTeX**

```bash
pandoc <文件名>.docx -o <文件名>.pdf
```

需要转换的文件：
- 操作手册 DOCX
- 代码材料 DOCX（前 30 页、后 30 页或全部）

### 官方提交网站是什么？

- 中国版权保护中心：https://www.ccopyright.com.cn/
- 著作权登记系统：https://register.ccopyright.com.cn/login.html
- 法规依据：https://www.gov.cn/zhengce/2002-02/20/content_5724627.htm

官方页面可能会调整，实际填报时以官网当前页面为准。

### 版本号应该填 V1.0 吗？

软著首次提交通常建议从 V1.0 开始。如果你的项目 package.json 中的版本号小于 V1.0（如 V0.1.0、V0.9.0），系统会提示你确认。

你可以选择：
- **V1.0**：软著首次提交通常用法，审核员更熟悉
- **项目实际版本号**：如果你的项目确实已经对外发布了低版本号

最终版本号以你在 `申请表信息.md` 中确认的字段为准，所有正式资料都会使用这个版本号。

### 申请表中"开发工具"应该填什么？

**填 IDE 名称**，例如：
- Visual Studio Code
- WebStorm
- IntelliJ IDEA
- Cursor

**不要填技术栈**，例如 React、Next.js、Vite、TypeScript 不应写到此字段。技术栈应写在"运行支撑环境/支持软件"字段。

## 适用范围

### 可以用于移动端或桌面端应用吗？

可以。software-copyright 支持多种项目类型：

- **Web 应用**：Vue、React、Next.js 等前端项目（默认最佳支持）
- **移动端应用**：UniApp、React Native、Flutter 项目
- **桌面端应用**：Electron、Tauri 项目
- **后端服务**：Python（FastAPI、Django）、Java（Spring Boot）等项目
- **全栈项目**：前后端代码都会被纳入候选

对于非 Web 项目，操作手册可能需要你手动补充更多截图和功能说明，因为自动截图功能主要面向浏览器页面。

## 扩展和贡献

### 如何添加新的平台适配器？

1. 在 `adapters/` 下创建新目录，如 `adapters/windsurf/`
2. 编写平台入口文件（SKILL.md 或对应格式），内容参考 `adapters/codex/SKILL.md`
3. 入口文件中引用 `core/scripts/` 下的脚本
4. 在 `install/install.py` 的 `PLATFORMS` 字典中添加：
   ```python
   "windsurf": {
       "display": "Windsurf",
       "adapter_dir": "windsurf",
       "target_path": ".windsurf/skills/software-copyright",
       "description": "Install to .windsurf/skills/software-copyright/ in current project",
   }
   ```
5. 测试安装：`python install/install.py --platform windsurf`
6. 提交 PR

## 其他问题

### 生成的材料能不能直接提交？

生成的是参考材料，建议提交前：
1. 用 Word/WPS 打开 DOCX 文件，检查内容和排版
2. 核对软件名称、版本号在所有文件中是否一致
3. 确认代码材料只来自你的真实项目
4. 补充或修正操作手册中不准确的内容
5. 将 DOCX 导出为 PDF 后按官网要求上传

### 操作手册中的截图预留位置怎么处理？

如果你在截图阶段选择了"跳过"，操作手册中会保留可见的截图预留文字，格式为：

```
【截图预留：请在此处插入"项目管理"页面或操作结果截图。】
```

你可以在 Word 中手动替换这些文字为实际截图，也可以重新运行工作流并选择截图方式。

### 多个项目可以合并为一次软著申请吗？

通常不建议。一次软著申请对应一个软件。如果你有多个独立项目，应分别申请。如果多个模块属于同一个软件系统，可以在业务理解阶段说明它们是同一软件的不同部分，然后在一个申请中覆盖。
