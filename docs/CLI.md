# CLI 使用文档

命令行实现位于 `wlan_sec_test_tool/cli/`（解析器、子命令与入口），根目录 `wlan_sec_test_tool_cli.py` 仅保留兼容薄入口；当前支持 **Windows 与 macOS**。

> ⚠️ 仅限学习研究、授权安全测试或本人拥有并控制的无线网络检查，详见 [合规说明](COMPLIANCE.md)。

---

## 安装

在 `pyproject.toml` 中注册了两个等价的控制台脚本：

| 命令 | 入口 |
|------|------|
| `wlan-sec-test-tool-cli` | `wlan_sec_test_tool.cli.main:main` |
| `wstt` | `wlan_sec_test_tool.cli.main:main` |

```bash
pip install -e .
wstt --version
```

不安装也可直接运行（推荐模块入口）：

```bash
python -m wlan_sec_test_tool.cli
```

兼容旧脚本入口：

```bash
python wlan_sec_test_tool_cli.py
```

> CLI 包实现位于 `wlan_sec_test_tool/cli/`，其中 `parser.py` 负责参数解析、`commands.py` 负责子命令、`main.py` 负责入口与错误映射，`__main__.py` 提供 `python -m wlan_sec_test_tool.cli` 入口。完整结构说明见 [工程结构与使用说明](ARCHITECTURE.md)。

---

## 子命令总览

| 子命令 | 说明 |
|--------|------|
| 无参数 / `shell` | 进入长驻 CLI 会话 |
| `interfaces` | 列出无线网卡及其序号 |
| `scan` | 扫描附近 Wi-Fi，打印序号、SSID、BSSID、安全类型；发现重复 SSID 时给出警告 |
| `test` | 对已授权目标 Wi-Fi 依次尝试密码候选值 |
| `--version` | 显示版本号 `1.3.1` |

帮助与常见参数错误已通过 `ChineseArgumentParser` 翻译成中文。

---

## 参数详解

### `scan`

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--iface-index` | 整数 | `0` | 无线网卡序号，可用 `interfaces` 查询 |
| `--scan-time` | 正数（秒） | `8.0` | 触发扫描后的等待时长 |

### `test`

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `--ssid` | 字符串 | 必填 | 目标 Wi-Fi 的 SSID |
| `--password-file` | 路径 | `passwords.txt` | 文本密码本路径 |
| `--dict-file` | 路径 | `dict/pwdict.json` | SSID 定向 JSON 密码字典路径（可不存在） |
| `--iface-index` | 整数 | `0` | 无线网卡序号 |
| `--security` | 枚举 | `auto` | 安全类型，可选值见下表 |
| `--scan-time` | 正数（秒） | `8.0` | Windows 下 `auto` 自动识别安全类型时的扫描等待时间 |
| `--connect-time` | 正数（秒） | `3.0` | 每次连接尝试的等待时间 |
| `--max-attempts` | 正整数 | 无限制 | 最多尝试的候选密码数量 |
| `--i-am-authorized` | 开关 | 必填 | 授权确认；未提供时拒绝运行 |

`--security` 可选值：`auto`、`WPA`、`WPAPSK`、`WPA2`、`WPA2PSK`、`WPA3`、`WPA3SAE`、`OPEN`。

---

## 常用示例

```bash
# 查看帮助与版本
wstt --help
wstt --version

# 列出无线网卡
wstt interfaces

# 使用 0 号网卡扫描 8 秒
wstt scan --iface-index 0 --scan-time 8

# 授权测试（安全类型自动识别）
wstt test --ssid "你的WiFi名称" --password-file passwords.txt --security WPA2PSK --i-am-authorized

# 指定最大尝试次数、自定义密码字典与连接等待时间
wstt test --ssid "你的WiFi名称" \
  --password-file "C:/Users/you/passwords.txt" \
  --dict-file "C:/Users/you/dict/pwdict.json" \
  --connect-time 5 --max-attempts 200 --i-am-authorized

# 进入长驻交互会话
wstt shell
```

> Windows 路径建议使用引号或正斜杠，例如 `"C:\Users\you\passwords.txt"` 或 `C:/Users/you/passwords.txt`。

---

## 候选密码加载顺序

`cmd_test` 按以下顺序产生候选密码（先 JSON 字典，后文本密码本）：

1. `load_json_passwords`：读取 `--dict-file` 中 `ssid` 与 `--ssid` 完全一致的条目，取非空字符串 `pwd`。文件不存在时跳过；路径不是文件、超过 20 MB 或 JSON 格式非法时报错退出。
2. `load_text_passwords`：逐行读取 `--password-file`，去除首尾空白并跳过空行；文件不存在时报错退出。

测试开始前会先断开当前连接；连接成功后立即断开并清理 Windows 网络配置文件。密码候选值不会输出到终端。

### 安全类型自动识别（Windows）

当 `--security auto` 且系统为 Windows 时，会先扫描一次，匹配扫描结果中同名 SSID 的 `auth` / `akm` / `cipher` 来构建 Profile；未找到则回退为 `WPA2PSK`。macOS 直接使用 `MacOSWiFi.connect(ssid, password)`。

---

## 长驻 CLI 会话

直接运行 `wstt` 或 `wstt shell` 进入会话，提示符为 `wstt>`：

| 会话命令 | 说明 |
|----------|------|
| `help` 或 `?` | 显示会话帮助 |
| `interfaces` | 列出无线网卡 |
| `scan --iface-index 0` | 扫描附近 Wi-Fi |
| `test --ssid "你的WiFi名称" --password-file passwords.txt --security WPA2PSK --i-am-authorized` | 执行授权测试 |
| `clear` 或 `cls` | 清屏 |
| `exit`、`quit` 或 `q` | 退出会话 |

会话中也支持输入带 `wstt` 前缀的完整命令，如 `wstt scan --iface-index 0`。`Ctrl+C` 可取消当前输入或中断命令。

---

## 退出码

| 退出码 | 含义 |
|--------|------|
| `0` | 命令成功，或测试找到可接受连接的候选密码 |
| `1` | 完成全部尝试，未发现可成功连接的候选密码 |
| `2` | 参数错误 / 运行时错误 / 缺少 `--i-am-authorized` / 达到 `--max-attempts` |
| `130` | 用户主动中断（`Ctrl+C`） |

---

## 平台限制

CLI 仅支持 Windows 与 macOS；Linux 下调用会提示 `当前系统暂不支持 CLI`。Linux 请使用 GUI 入口，详见 [平台与依赖说明](PLATFORMS.md)。

*最后更新时间：2026-12-28*
