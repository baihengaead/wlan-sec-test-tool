# 无线网络安全测试工具

<div align="center">

![Python](https://img.shields.io/badge/Python-3.11%2B-blue)
![PySide6](https://img.shields.io/badge/PySide6-6.7.2%2B-brightgreen)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Version](https://img.shields.io/badge/Version-1.3.1-orange)
![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)

**基于 Python + PySide6 的跨平台无线网络安全测试工具（规范包结构 + 薄入口）**

[快速开始](#-快速开始) • [CLI 使用](#-cli-使用) • [GUI 使用](#-gui-使用) • [合规与法律声明](#-合规与法律声明) • [详细文档](#-详细文档)

</div>

---

<font color="red"><b>本项目所涉及的技术、思路和工具仅供学习交流以及合法合规的安全技术研究，任何人不得将其用于非法用途和盈利，不得将其用于非授权渗透测试，否则后果自行承担，与本项目无关。使用前请先阅读 [合规与法律声明](#-合规与法律声明) 以及 [相关法律法规](https://github.com/baihengaead/Awesome-Laws)。</b></font>

---

## 📋 项目简介

无线网络安全测试工具（原 WIFI 暴力破解工具，以技术名称命名）是基于 Python 开发的跨平台图形界面与命令行工具。通过使用自定义密码本 / 密码字典对**已授权**的目标 WiFi 进行连接测试，判断其是否存在弱口令或其他安全风险。

支持测试 WPA、WPAPSK、WPA2、WPA2PSK、WPA3、WPA3SAE、OPEN 安全协议。

### ✨ 核心特性

- 🖥️ **GUI + CLI 双入口**：PySide6 图形界面与 `wstt` 命令行入口，覆盖桌面交互与自动化场景
- 🌍 **跨平台适配**：Windows / Linux 使用 pywifi，macOS 使用内置 `wifi_macos.py`（CoreWLAN）
- 🔐 **授权确认机制**：CLI `test` 子命令必须显式传入 `--i-am-authorized`，GUI 启动弹出免责声明确认
- 📡 **安全协议覆盖**：支持 WPA / WPA2 / WPA3 系列及 OPEN，可自动识别目标安全类型
- ⚙️ **可调扫描 / 连接延时**：适配不同无线网卡的扫描与连接耗时，提高测试准确性
- 📚 **双密码来源**：文本密码本 `passwords.txt` + SSID 定向 JSON 密码字典 `dict/pwdict.json`
- 🚦 **暂停、终止与多开并发**：GUI 支持随时暂停 / 停止，多网卡可并发运行
- 📝 **本地持久化**：配置、日志自动落盘，便于审计与复盘
- ⚖️ **合规优先**：内置免责声明、法律法规链接与授权约束

### 🛠️ 技术栈

| 分类 | 技术 |
|------|------|
| **开发语言** | Python 3.11+（推荐 3.11.9） |
| **GUI** | PySide6 ≥ 6.7.2、Qt Designer (`.ui`) |
| **无线后端（Windows / Linux）** | [pywifi](https://github.com/baihengaead/pywifi)、comtypes（Windows）、pywin32（Windows 互斥锁） |
| **无线后端（macOS）** | 内置 `wlan_sec_test_tool/backend/macos.py`（兼容入口 `wifi_macos.py`）、CoreWLAN、system_profiler、networksetup |
| **CLI** | argparse（中文帮助）、`wlan-sec-test-tool-cli` / `wstt` 入口 |
| **依赖与打包** | pyobjc-framework-CoreWLAN、PyInstaller ≥ 6.9.0（`build` 可选依赖） |
| **许可证** | MIT License |

---

## 🚀 快速开始

### ⚡ 前置要求

- Python ≥ 3.11.x（推荐：3.11.9）
- 具备扫描与连接能力的无线网卡
- Windows 10+ / Ubuntu 22.04+（实验性）/ macOS 12 (Monterey)+

### 💻 1. 安装依赖

按操作系统选择对应的可选依赖（同时安装 CLI 入口 `wstt`）：

**Windows 用户：**
```bash
pip install -e ".[win]"
```

**Linux 用户（实验性）：**
```bash
pip install -e ".[linux]"
```

**macOS 用户：**
```bash
pip install -e ".[macos]"
```

> 公共 GUI 依赖见 `requirements.txt`（`pip install -r requirements.txt` 仅安装 `PySide6`）。
> 需要打包时可执行 `pip install -e ".[build]"` 安装 PyInstaller。
> PowerShell 中方括号需加引号，避免被解析为通配符。

### 🖥️ 2. 启动 GUI

推荐使用包级入口（在项目根目录执行）：

```bash
python -m wlan_sec_test_tool
```

兼容旧命令：

```bash
python wlan_sec_test_tool.py
```

✅ 启动后先阅读并确认合规声明弹窗，再依次「扫描WiFi」→ 选择目标 WiFi → 选择密码本 →「开始」

### ⌨️ 3. 启动 CLI

推荐使用已安装的控制台命令或模块入口：

```bash
wstt interfaces
wstt scan --iface-index 0
wstt test --ssid "你的WiFi名称" --password-file passwords.txt --security WPA2PSK --i-am-authorized

# 未安装时也可直接使用模块入口
python -m wlan_sec_test_tool.cli interfaces
```

兼容旧命令：

```bash
python wlan_sec_test_tool_cli.py
```

⚠️ `test` 子命令必须携带 `--i-am-authorized`，否则拒绝运行。

### 🧪 4. 运行测试

```bash
python -m unittest discover -s tests
```

📖 详细说明：[工程结构与使用说明](docs/ARCHITECTURE.md) | [CLI 使用文档](docs/CLI.md) | [GUI 使用文档](docs/GUI.md) | [平台与依赖说明](docs/PLATFORMS.md)

---

## 📁 项目结构

```
wifi-crack-tools/
├── 📄 README.md                      # 项目说明（本文件）
├── 📄 pyproject.toml                 # 包元数据、脚本入口与平台可选依赖（v1.3.1）
├── 📄 LICENSE                        # MIT 开源协议
├── 📄 requirements.txt               # 公共 GUI 依赖（PySide6）
├── 🐍 wlan_sec_test_tool.py          # GUI 兼容薄入口
├── 🐍 wlan_sec_test_tool_cli.py      # CLI 兼容薄入口
├── 🎨 wlan_sec_test_tool_gui.py      # 界面代码兼容薄入口
├── 🎨 wlan_sec_test_tool_gui.ui      # Qt Designer 界面源文件
├── 🐍 wifi_macos.py                  # macOS 后端兼容薄入口
├── 📦 wlan_sec_test_tool/            # 核心包
│   ├── core/                         # 模型、异常、日志、密码源、后端抽象、测试服务
│   ├── config/                       # 路径与 settings.json 存储
│   ├── backend/                      # macOS 后端实现（macos.py）
│   ├── cli/                          # CLI 解析器、子命令、入口与 __main__.py
│   ├── gui/                          # 界面代码、信号桥、控制器、主窗口与启动流程
│   ├── system/                       # 跨平台单实例锁
│   ├── __init__.py                   # 版本号与公共常量
│   └── __main__.py                   # python -m wlan_sec_test_tool 入口
├── 🧪 tests/                         # 标准库 unittest 单元测试
└── 📂 docs/                          # 详细文档
    ├── ARCHITECTURE.md               # 工程结构、新旧文件对应与二次开发说明
    ├── COMPLIANCE.md                 # 免责声明、公告与法律法规
    ├── CLI.md                        # CLI 命令与参数详解
    ├── GUI.md                        # GUI 使用说明
    ├── FILE_FORMATS.md               # 密码本、字典、配置与日志格式
    ├── PLATFORMS.md                  # 平台适配与依赖说明
    └── FAQ.md                        # 常见问题
```

> 运行时会自动生成 `/config`、`/dict`、`/log` 目录，详见 [文件格式说明](docs/FILE_FORMATS.md)。

### 🔁 旧文件去哪了？

旧单体脚本中的业务实现已全部迁移到 `wlan_sec_test_tool/` 包内并删除；根目录保留的 4 个旧文件只是无业务逻辑的兼容薄入口：

| 旧文件 | 新位置 | 根目录文件现状 |
|--------|--------|----------------|
| `wlan_sec_test_tool.py` | `wlan_sec_test_tool/gui/` | 仅调用新 GUI 入口 |
| `wlan_sec_test_tool_cli.py` | `wlan_sec_test_tool/cli/` | 仅重导出 CLI 接口 |
| `wlan_sec_test_tool_gui.py` | `wlan_sec_test_tool/gui/ui_main_window.py` | 仅重导出 `Ui_MainWindow` |
| `wifi_macos.py` | `wlan_sec_test_tool/backend/macos.py` | 仅重导出 macOS 后端类 |

建议保留兼容入口以兼容旧命令与旧文档；若确认不再需要，可删除并同步清理 `pyproject.toml` 的 `py-modules`，详见 [工程结构与使用说明](docs/ARCHITECTURE.md)。

---

## ⌨️ CLI 使用

| 子命令 | 说明 |
|--------|------|
| `shell` | 进入长驻 CLI 会话（无参数启动时默认进入） |
| `interfaces` | 列出无线网卡及序号 |
| `scan` | 扫描附近 Wi-Fi，输出 SSID / BSSID / 安全类型 |
| `test` | 使用密码候选值测试**已授权**的 Wi-Fi |
| `--version` | 显示程序版本 |

**授权测试示例：**
```bash
wstt test --ssid "你的WiFi名称" --password-file passwords.txt --security WPA2PSK --i-am-authorized
```

📖 完整参数表、候选密码加载顺序、退出码与长驻会话说明见：[CLI 使用文档](docs/CLI.md)

---

## 🖥️ GUI 使用

1. **调优延时**：先测试本机无线网卡扫描与连接的最佳延时，再设置「扫描时间」与「连接间隔」
2. **扫描WiFi**：点击「扫描WiFi」，选择目标网络与安全类型
3. **选择密码本**：点击「更换密码本」选择 `.txt` 文件（默认 `./passwords.txt`）
4. **开始测试**：点击「开始」，过程中可随时「暂停」或「停止」
5. **多开并发**：多网卡设备可开启多个实例并发测试；单网卡设备通过互斥锁限制单实例运行

📖 详细操作流程见：[GUI 使用文档](docs/GUI.md)

---

## ⚖️ 合规与法律声明

> **请所有用户、贡献者及访客务必仔细阅读以下内容。本项目始终致力于合法、合规的安全技术研究与教育，任何滥用或违规传播行为均与项目初衷相悖，并将受到严正谴责。**

### 免责声明以及使用忠告

<font color="red"><b>本项目所涉及的技术、思路和工具仅供学习交流以及合法合规的安全技术研究，任何人不得将其用于非法用途和盈利，不得将其用于非授权渗透测试，否则后果自行承担，与本项目无关。使用本项目前请先阅读[法律法规](https://github.com/baihengaead/Awesome-Laws)。</b></font>

### ⛔ 严正谴责违规传播行为

我们近期发现，社交媒体上存在大量<font color="red"><b>未经授权</b></font>的二次分发、修改或传播本项目代码及衍生作品的行为。部分传播者**擅自删除或未包含项目原版的关键合规声明**（如 [MIT 开源协议](LICENSE)、免责声明），对用户产生严重误导，极大地增加了技术被滥用的法律与安全风险。

我们在此明确声明：

1. **任何未完整保留原项目全部版权信息、开源协议（MIT License）及合规免责声明的分发行为，均属违规。**
2. **任何利用本项目发文暗示、鼓励他人用于未授权网络访问的推广行为，均属恶意滥用。**
3. 项目维护者（开发者）与上述违规传播行为**无任何关联**，且**坚决反对**一切滥用。

<font color="red"><b>违规传播者必须立即停止违规传播行为，并删除违规文章以及相关媒体内容，因违规传播所引发的一切法律后果由违规传播者自行承担！</b></font>

### ✅ 何为合法、合规的使用场景

**再次强调！** 本项目代码、工具及思想，**仅限于以下合规场景**：

- **学术研究与安全教学**：在受控的实验室或课堂环境中，用于学习无线网络安全原理。
- **已授权的渗透测试**：在**已获得目标系统所有者明确书面授权**的前提下，用于安全评估与漏洞验证。
- **个人设备安全测试**：**仅限**用于测试您个人**完全拥有并控制**的网络设备（如自家的路由器）。

**任何超出上述范围的用途，均可构成违法行为。**

### 📢 鼓励举报违规内容

为维护社区健康，我们**强烈鼓励并欢迎**社区成员协助监督。如果您发现任何社交媒体、论坛、视频平台或网站存在违规传播本项目的内容，或任何讨论试图将本项目引导至非法用途（如攻击他人网络、索取密码字典）：

- **最佳途径**：在本仓库的 [Issues](https://github.com/baihengaead/wlan-sec-test-tool/issues) 页面创建新问题，标题注明 `[违规举报]`，并提供违规内容的**可公开访问链接**及相关截图。
- 也可直接在违规内容所在平台点击举报 / 投诉。

我们将对有效举报进行核实，并视情况采取公开警告、向相关平台发起举报 / 投诉等措施。

### ⚖️ 最终声明与风险自担

1. **开发者免责**：项目维护者严格履行了告知义务。用户因**未遵守本声明及项目文档中的合规警告**而导致的任何法律纠纷、安全事件及财产损失，**均由用户及违规传播者自行承担全部责任**，与项目维护者无关。
2. **法律底线**：请严格遵守 [《中华人民共和国网络安全法》](https://flk.npc.gov.cn/detail?id=021e7d7684474107b8f3febbb1c4f8b5&fileId=&type=&title=%E4%B8%AD%E5%8D%8E%E4%BA%BA%E6%B0%91%E5%85%B1%E5%92%8C%E5%9B%BD%E7%BD%91%E7%BB%9C%E5%AE%89%E5%85%A8%E6%B3%95)、[《刑法》](https://flk.npc.gov.cn/detail?id=ff808181796a636a0179822a19640c92&fileId=&type=&title=%E4%B8%AD%E5%8D%8E%E4%BA%BA%E6%B0%91%E5%85%B1%E5%92%8C%E5%9B%BD%E5%88%91%E6%B3%95) 及 [相关法律法规](https://github.com/Threekiii/Awesome-Laws)（[国家法律法规数据库](https://flk.npc.gov.cn/index)）。技术探索的底线是法律，任何违法行为都将受到法律制裁。

**请珍惜开源环境，共同维护技术研究的纯洁性与合法性，将技术力量用于建设而非破坏。**

### 代码内置的合规约束

- **CLI 强制授权**：执行 `test` 必须显式传入 `--i-am-authorized`，未提供时直接拒绝运行；每次测试前打印安全测试说明，且密码候选值不会输出到终端。
- **GUI 免责确认**：启动时在日志区输出合规声明并弹出确认对话框；选择「关闭」即退出程序，选择「我已阅读并同意」后继续使用。

📖 完整版（含公告原文与维护者落款）：[docs/COMPLIANCE.md](docs/COMPLIANCE.md)

---

## ⚙️ 配置文件与数据文件

| 路径 | 说明 |
|------|------|
| `./passwords.txt` | 文本密码本，每行一个密码 |
| `./dict/pwdict.json` | SSID 定向密码字典（`ssid` / `pwd`） |
| `./config/settings.json` | GUI 设置（扫描时间、连接时间、密码本路径） |
| `./log/wifi_test_log_YYYYMMDD.txt` | 按日期归档的运行日志 |

📖 格式与示例：[docs/FILE_FORMATS.md](docs/FILE_FORMATS.md)

---

## ❓ 常见问题

| 问题 | 简要解答 |
|------|---------|
| 扫描不到 WiFi？ | 确认 WLAN 已开启、网卡支持扫描，适当增大扫描时间 |
| 连接成功率低？ | 调整「扫描时间」与「连接间隔」以匹配网卡延时 |
| 单网卡无法多开？ | 设计如此，通过系统互斥锁限制单实例；多开需至少 2 个无线网卡 |
| CLI 提示拒绝运行？ | `test` 命令需显式传入 `--i-am-authorized` |

📖 更多排错说明：[docs/FAQ.md](docs/FAQ.md)

---

## 📖 详细文档

| 文档 | 内容 |
|------|------|
| [ARCHITECTURE.md](docs/ARCHITECTURE.md) | 重构后的包结构、新旧文件对应、推荐入口、模块导入与二次开发说明 |
| [COMPLIANCE.md](docs/COMPLIANCE.md) | 免责声明、重要公告、合规场景、法律法规与举报方式 |
| [CLI.md](docs/CLI.md) | 命令行安装、子命令、参数、示例与退出码 |
| [GUI.md](docs/GUI.md) | 图形界面操作、多开并发、内置合规弹窗 |
| [FILE_FORMATS.md](docs/FILE_FORMATS.md) | 密码本、JSON 字典、配置与日志格式 |
| [PLATFORMS.md](docs/PLATFORMS.md) | 系统要求、依赖矩阵、平台后端与打包 |
| [FAQ.md](docs/FAQ.md) | 常见问题与故障排查 |

---

## 🤝 贡献指南

1. Fork 本仓库
2. 创建特性分支：`git checkout -b feature/AmazingFeature`
3. 提交更改：`git commit -m 'Add some AmazingFeature'`
4. 推送分支：`git push origin feature/AmazingFeature`
5. 提交 Pull Request，并确保未删减版权信息、MIT 协议及合规免责声明

---

## 📄 许可证

本项目基于 [MIT License](LICENSE) 开源（Copyright (c) 2024 baihengaead），仅供学习交流使用。

---

## 📞 联系方式

如有问题或建议，欢迎在 [项目仓库 Issues](https://github.com/baihengaead/wlan-sec-test-tool/issues) 提出；违规内容举报请创建标题为 `[违规举报]` 的 Issue，详见 [合规文档](docs/COMPLIANCE.md)。

---

*最后更新时间：2026-12-28*  
*当前版本：v1.3.1*
