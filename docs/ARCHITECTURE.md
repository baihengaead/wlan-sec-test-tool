# 工程结构与使用说明

本文档说明重构后的 `wlan_sec_test_tool` 包结构、统一入口、旧文件的处理方式以及二次开发方式。

---

## 一、旧代码处理方式

原来的单体脚本已拆分为包内模块，**旧的业务实现已经全部迁出并删除**，根目录只保留 4 个兼容薄入口：

| 原文件 | 现在的位置 | 根目录文件现状 |
|--------|-----------|----------------|
| `wlan_sec_test_tool.py`（GUI 主程序） | `wlan_sec_test_tool/gui/`（`app.py`、`main_window.py`、`controller.py`、`bridge.py`） | 仅调用 `gui.app.main()` 的兼容入口 |
| `wlan_sec_test_tool_cli.py`（CLI 主程序） | `wlan_sec_test_tool/cli/`（`parser.py`、`commands.py`、`main.py`） | 仅重导出 CLI 公开接口的兼容入口 |
| `wlan_sec_test_tool_gui.py`（生成的界面代码） | `wlan_sec_test_tool/gui/ui_main_window.py` | 仅重导出 `Ui_MainWindow` 的兼容入口 |
| `wifi_macos.py`（macOS 后端） | `wlan_sec_test_tool/backend/macos.py` | 仅重导出 macOS 后端类的兼容入口 |
| `wlan_sec_test_tool_gui.ui`（界面设计源文件） | 仍位于根目录，负责生成 `wlan_sec_test_tool/gui/ui_main_window.py` | 保留为唯一的界面设计源文件 |

### 为什么暂时不删除根目录兼容文件？

- 保持既有命令 `python wlan_sec_test_tool.py`、`python wlan_sec_test_tool_cli.py` 可用；
- 保持旧文档与旧第三方代码中的 `import wifi_macos`、`from wlan_sec_test_tool_gui import Ui_MainWindow` 继续有效；
- 兼容文件不包含业务逻辑，不会与包内实现产生双份代码漂移。

### 如果确定不再需要旧入口

可以删除根目录的 4 个兼容文件，同时需要同步修改：

1. `pyproject.toml` 中的 `py-modules`（移除 `wifi_macos`、`wlan_sec_test_tool_cli`、`wlan_sec_test_tool_gui`）；
2. `README.md` 与 `docs/` 中关于 `python wlan_sec_test_tool.py`、`python wlan_sec_test_tool_cli.py` 的示例；
3. 任何依赖旧导入路径的外部脚本或打包脚本。

建议保留到不再有旧用法依赖为止。

---

## 二、推荐入口

| 用途 | 推荐命令（新方式） | 兼容命令（旧方式） |
|------|-------------------|-------------------|
| 启动 GUI | `python -m wlan_sec_test_tool` | `python wlan_sec_test_tool.py` |
| 启动 CLI | `wstt ...` / `python -m wlan_sec_test_tool.cli ...` | `python wlan_sec_test_tool_cli.py ...` |
| 运行测试 | `python -m unittest discover -s tests` | — |
| 重新生成界面代码 | `pyside6-uic wlan_sec_test_tool_gui.ui -o wlan_sec_test_tool/gui/ui_main_window.py` | — |

> 使用 `python -m ...` 方式前，请在项目根目录执行，或先执行 `pip install -e .`（Windows 使用 `pip install -e ".[win]"`）。

---

## 三、包结构

```
wlan_sec_test_tool/
├── __init__.py                 # 版本号与应用名常量
├── __main__.py                 # python -m wlan_sec_test_tool 启动 GUI
├── core/                       # 与界面无关的核心能力
│   ├── errors.py               # ToolError 及其子类
│   ├── models.py               # AppSettings、TestEvent、TestEventType、TestOutcome 等
│   ├── logger.py               # AppLogger：按日日志文件 + 界面回调
│   ├── passwords.py            # 文本密码本与 JSON 字典流式加载
│   ├── wifi_backend.py         # 后端加载、网卡枚举、扫描、profile 与单次连接原语
│   └── tester.py               # TestControl 暂停/停止控制、ConnectionTester 事件流测试
├── config/
│   └── settings.py             # ProjectPaths 与 SettingsStore（容错读写 settings.json）
├── backend/
│   └── macos.py                # macOS CoreWLAN / system_profiler / networksetup 后端
├── cli/
│   ├── __main__.py             # python -m wlan_sec_test_tool.cli 启动 CLI
│   ├── parser.py               # 中文帮助参数解析器
│   ├── commands.py             # interfaces / scan / test / shell 子命令
│   └── main.py                 # CLI 入口与顶层错误映射
├── gui/
│   ├── ui_main_window.py       # 由 .ui 生成
│   ├── bridge.py               # GuiBridge 静态信号桥
│   ├── controller.py           # WiFiController 业务调度
│   ├── main_window.py          # MainWindow 界面状态机与日志渲染
│   └── app.py                  # 启动流程、合规确认与单实例锁
└── system/
    └── mutex.py                # Windows 互斥量 / POSIX 文件锁
```

---

## 四、模块职责与常用导入

| 想做什么 | 推荐导入 |
|----------|----------|
| 读取/保存配置与路径 | `from wlan_sec_test_tool.config import ProjectPaths, SettingsStore` |
| 加载密码本或字典 | `from wlan_sec_test_tool.core.passwords import load_text_passwords, load_json_passwords, iter_password_candidates` |
| 获取无线后端与网卡 | `from wlan_sec_test_tool.core.wifi_backend import load_wifi_api, get_interfaces, scan_networks` |
| 执行一次可暂停/停止的测试 | `from wlan_sec_test_tool.core.tester import ConnectionTester, TestControl` |
| 写业务日志 | `from wlan_sec_test_tool.core.logger import AppLogger` |
| 使用统一异常 | `from wlan_sec_test_tool.core.errors import ToolError, AuthorizationError, PasswordSourceError, WiFiBackendError` |
| 单实例锁 | `from wlan_sec_test_tool.system import create_instance_lock` |
| CLI 入口 | `from wlan_sec_test_tool.cli.main import main` |
| GUI 入口 | `from wlan_sec_test_tool.gui.app import main` |

---

## 五、GUI 开发说明

- 界面视觉与布局统一维护在根目录 `wlan_sec_test_tool_gui.ui` 中（包含 QSS），修改 `.ui` 后执行：

  ```bash
  pyside6-uic wlan_sec_test_tool_gui.ui -o wlan_sec_test_tool/gui/ui_main_window.py
  ```

- `MainWindow` 只负责界面状态机、状态徽章与日志渲染，不直接执行阻塞操作；
- `WiFiController` 在后台 `daemon` 线程中执行扫描与测试，通过 `GuiBridge` 的静态信号与主线程通信；
- 界面控件 `objectName` 保持不变：`cbo_wifi_name`、`cbo_security_type`、`cbo_wnic`、`dbl_scan_time`、`dbl_connect_time`、`btn_change_pwd_file`、`btn_refresh_wifi`、`btn_start`、`btn_pause_or_resume`、`btn_stop`、`txt_log_msg_info`、`lbl_using_pwd_file`，新增 `lbl_status`、`btn_clear_log`、`pwdCard`、`actionBar`、`statusBar`。

---

## 六、测试

```bash
python -m unittest discover -s tests
```

测试不访问真实无线网卡，使用替身后端验证配置容错、密码源加载、暂停/停止控制、事件流、macOS 输出解析、CLI 参数与退出码。

---

*最后更新时间：2026-12-29*
