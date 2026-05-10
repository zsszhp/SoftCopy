# 5 分钟快速上手

本指南帮助你在 5 分钟内开始使用 software-copyright 生成软著申请资料。

## 第 1 步：克隆仓库

```bash
git clone https://github.com/Fokkyp/software-copyright.git
cd software-copyright
```

不会用 Git？打开 GitHub 仓库页面，点击 `Code` -> `Download ZIP`，解压后进入目录。

## 第 2 步：安装到你的平台

根据你使用的 AI 编程助手，选择对应的安装命令：

```bash
# 自动检测平台（推荐）
python install/install.py

# 或手动指定平台
python install/install.py --platform codex        # Codex (OpenAI)
python install/install.py --platform claude-code   # Claude Code (Anthropic)
python install/install.py --platform comate        # Comate (百度)
python install/install.py --platform trae          # Trae (字节跳动)
```

Windows 用户也可以用 PowerShell：

```powershell
.\install\install.ps1 -Platform codex
```

Linux/macOS 用户也可以用 Shell：

```bash
bash install/install.sh --platform codex
```

安装成功后会提示安装路径。更多细节见 [平台安装指南](platform-guide.md)。

## 第 3 步：打开 AI 编程助手

重启你的 AI 编程助手会话（如果之前已打开），然后打开需要生成软著资料的项目。

输入以下任意一条触发指令：

```
帮我生成软著申请资料
```

```
生成软件著作权申请材料
```

```
使用 software-copyright 生成当前项目的软著资料
```

## 第 4 步：按照 7 道门禁逐步确认

工作流会在以下 7 个关键节点暂停，等待你确认后才会继续：

| 序号 | 门禁阶段 | 你需要做什么 |
| --- | --- | --- |
| 1 | 环境确认 | 确认 DOCX 生成方式（完整环境或兜底方案） |
| 2 | 业务理解 | 确认软件行业、目标用户、核心功能和申请口径 |
| 3 | 申请表字段 | 补全并确认软件名称、版本号、著作权人、开发环境等 |
| 4 | 代码选择 | 确认或修改要从项目中抽取的代码文件和行段 |
| 5 | 截图方式 | 选择截图获取方式（MCP / Computer Use / 手动 / 跳过） |
| 6 | Markdown 确认 | 整体确认所有草稿内容是否准确 |
| 7 | 最终验证 | 确认生成的 Word/TXT 文件完整且一致 |

每次暂停时，AI 会明确告诉你 `STOP_FOR_USER` 和 `NEXT_ACTION`，按提示回复即可。

## 第 5 步：拿到你的材料

全部确认完成后，在当前项目目录下会生成：

```text
软件著作权申请资料/
├── 草稿/                          # 可审阅的 Markdown 中间文件
│   ├── 业务理解.md
│   ├── 申请表信息.md
│   ├── 操作手册.md
│   ├── 代码-前30页.md
│   ├── 代码-后30页.md
│   └── ...
└── 正式资料/                       # 最终提交材料
    ├── 申请表信息.txt              # 官网填报对照文件
    ├── <软件名称>_操作手册.docx    # 操作手册 Word
    ├── <软件名称>-代码(前30页).docx
    ├── <软件名称>-代码(后30页).docx
    └── 生成报告.md
```

**下一步：** 打开中国版权保护中心官网 https://www.ccopyright.com.cn/ ，按 `申请表信息.txt` 中的字段对照填写申请表，将 DOCX 文件导出为 PDF 后上传。

---

遇到问题？查看 [常见问题](faq.md) 或 [平台安装指南](platform-guide.md)。
