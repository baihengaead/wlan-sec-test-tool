# 平台支持与依赖说明

---

## 开发环境与系统要求

- Python ≥ 3.11.x（推荐：3.11.9）
- Windows 10 及以上
- Ubuntu 22.04 及以上版本 **（实验性）**
- 其它支持 Python 3.11.x 以上的 Linux 系统 **（实验性）**
- macOS 12 (Monterey) 及以上

---

## 核心模块与依赖矩阵

公共 GUI 依赖声明于 `[project].dependencies`（`PySide6>=6.7.2`，同时对应 `requirements.txt`）；平台差异与打包工具声明于 `pyproject.toml` 的 `[project.optional-dependencies]`：

| 平台 / 用途 | WiFi 后端 | 可选依赖组（`extras`） | 额外依赖 |
|------|-----------|----------------|---------|
| Windows | [pywifi](https://github.com/baihengaead/pywifi) | `win` | pywifi、comtypes>=1.1.14、pywin32>=306 |
| Linux（实验性） | pywifi | `linux` | pywifi |
| macOS | 内置 `wlan_sec_test_tool/backend/macos.py`（CoreWLAN，兼容入口 `wifi_macos.py`） | `macos` | pyobjc-core>=10.0、pyobjc-framework-CoreWLAN>=10.0 |
| 打包构建 | — | `build` | pyinstaller>=6.9.0 |

安装示例（会同时安装 CLI 入口 `wstt`）：

```bash
# Windows
pip install -e ".[win]"

# Linux（实验性）
pip install -e ".[linux]"

# macOS
pip install -e ".[macos]"

# 仅安装公共 GUI 依赖
pip install -r requirements.txt

# 需要打包时安装 PyInstaller
pip install -e ".[build]"
```

> PowerShell 中方括号需加引号（如 `".[win]"`），避免被解析为通配符。

---

## 入口支持情况

| 入口 | Windows | Linux | macOS |
|------|---------|-------|-------|
| GUI：`python -m wlan_sec_test_tool` / `python wlan_sec_test_tool.py` | ✅ | ✅（实验性） | ✅ |
| CLI：`wstt` / `python -m wlan_sec_test_tool.cli` / `python wlan_sec_test_tool_cli.py` | ✅ | ❌（明确拒绝） | ✅ |

入口选择逻辑：

- `platform.system() == "Darwin"` → 加载 `wlan_sec_test_tool.backend.macos` 的 `MacOSWiFi` / `MacOSConst` / `MacOSProfile`
- GUI 在 Windows / Linux → 加载 `pywifi` 的 `PyWiFi` / `const` / `Profile`
- CLI 在 Windows → 加载 `pywifi`；在 Linux 下明确拒绝运行（保持原有行为）

---

## macOS 后端：`wlan_sec_test_tool/backend/macos.py`

macOS 13 起 `airport` 工具已废弃、macOS 15 起被移除，因此项目内置 `wlan_sec_test_tool/backend/macos.py`（根目录 `wifi_macos.py` 为兼容薄入口）提供与 pywifi 兼容的接口，无需 pywifi：

- **主动扫描**：通过 `pyobjc-framework-CoreWLAN` 调用 `CWWiFiClient` 的 `scanForNetworksWithName_error_` 刷新系统缓存；若已授权定位服务可直接获取 SSID / BSSID，否则回退到 `system_profiler`。
- **状态查询与连接**：通过 `networksetup -getairportnetwork`、`-setairportnetwork`、`-setairportpower` 实现断开、连接与状态判断。
- **兼容层**：提供 `MacOSWiFi`、`MacOSWiFiInterface`、`MacOSConst`、`MacOSProfile`、`MacOSWiFiStatus`、`WiFiNetwork`，对齐 pywifi 的调用方式，使 GUI 与 CLI 无需为 macOS 编写独立流程。
- **扫描字段**：`WiFiNetwork` 包含 `ssid`、`bssid`、`rssi`、`channel`、`security`，并依据 `security` 字符串推断 `akm` 值以兼容 pywifi 的 Profile。

---

## Windows / Linux 后端行为

- 使用 pywifi 的 `Profile` 设置 `ssid`、`auth`、`akm`、`cipher`、`key`，通过 `add_network_profile` / `connect` / `remove_network_profile` 完成一次连接尝试。
- 安全类型映射：
  - Windows：`pywifi._wifiutil_win.akm_str_to_value_dict`（CLI 中附带常量回退表）
  - Linux：`pywifi._wifiutil_linux.display_str_to_key`（仅 GUI）
- 扫描结果按 SSID 去重并过滤空 SSID；GUI 在扫描时保存每个 SSID 对应的 Profile，用于「自动」安全类型模式。

---

## 单实例互斥锁（多开限制）

程序仅检测到 1 个无线网卡时，通过系统级锁限制同时只能运行一个实例；检测到多个网卡时允许多开并发：

| 平台 | 锁机制 | 标识 |
|------|--------|------|
| Windows | 命名互斥量 `CreateMutex` | `Global/wifi_crack_tool_mutex`（错误码 183 表示已有实例） |
| Linux | 文件锁 `fcntl.flock` | `/tmp/wifi_crack_tool.lock` |
| macOS | 文件锁 `fcntl.flock` | `/tmp/wifi_crack_tool_macos.lock` |

---

## 打包分发

通过 `pip install -e ".[build]"` 安装可选的 `build` 依赖组（`pyinstaller>=6.9.0`），即可使用 PyInstaller 将 GUI 或 CLI 打包为独立可执行文件；打包时请包含整个 `wlan_sec_test_tool` 包（界面代码在 `wlan_sec_test_tool/gui/`，macOS 后端在 `wlan_sec_test_tool/backend/macos.py`，根目录同名脚本为兼容入口），并完整保留 `LICENSE` 与合规免责声明。

*最后更新时间：2026-12-28*
