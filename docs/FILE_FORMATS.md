# 文件格式说明

程序运行时会在项目根目录（自动识别包含 `pyproject.toml` 与 `tool/` 的目录；若当前工作目录不是项目根目录，会自动回退到源码根目录）创建以下目录与文件（均已在 `.gitignore` 中忽略）：

| 路径 | 用途 |
|------|------|
| `./passwords.txt` | 文本密码本（默认路径，可在 GUI 中更换） |
| `./dict/pwdict.json` | SSID 定向密码字典 |
| `./config/settings.json` | GUI 配置文件 |
| `./log/wifi_test_log_YYYYMMDD.txt` | 按日期归档的运行日志 |

---

## 密码本：`passwords.txt`

默认路径 `./passwords.txt`，每行一个密码，读取时会自动去除首尾空白并跳过空行：

```txt
password1
password2
password3
```

- GUI 中通过「更换密码本」选择 `.txt` 文件；其他格式会提示「密码本类型错误」。
- CLI 中通过 `--password-file` 指定路径；文件不存在时会报错退出。
- 建议将密码本放在项目根目录或提供绝对路径。

---

## 密码字典：`dict/pwdict.json`

文件路径 `./dict/pwdict.json`，顶层为对象数组，每个对象包含 `ssid` 与 `pwd`：

```json
[
    {
        "ssid": "wifi_1",
        "pwd": "password1"
    },
    {
        "ssid": "wifi_2",
        "pwd": "password2"
    },
    {
        "ssid": "wifi_3",
        "pwd": "password3"
    }
]
```

**解析规则（CLI）：**

- 文件不存在时跳过，不影响文本密码本的使用。
- 文件大小不得超过 `20 MB`（`MAX_JSON_DICT_BYTES`）。
- 顶层必须是 JSON 列表；JSON 格式非法或顶层类型不符时报错退出。
- 仅选取 `ssid` 与目标 SSID 完全一致、且 `pwd` 为非空字符串的条目。

GUI 与 CLI 均优先尝试密码字典中匹配目标 SSID 的密码，再顺序尝试文本密码本。

---

## 配置文件：`config/settings.json`

由 GUI 首次启动时自动生成：

```json
{
    "scan_time": 8,
    "connect_time": 3,
    "pwd_txt_path": "passwords.txt"
}
```

| 字段 | 说明 | 默认值 |
|------|------|--------|
| `scan_time` | 扫描等待时间（秒） | `8` |
| `connect_time` | 每次连接尝试的等待时间（秒） | `3` |
| `pwd_txt_path` | 当前使用的密码本路径 | `passwords.txt` |

- 调整界面上的「扫描时间」与「连接间隔」会实时更新内存中的配置，并在程序正常退出时写回文件。
- 若默认 `passwords.txt` 不存在，启动时 `pwd_txt_path` 会被置为空字符串，退出时若仍为空则恢复为 `passwords.txt`。

---

## 日志：`log/wifi_test_log_YYYYMMDD.txt`

日志文件名按日期生成，例如 `wifi_test_log_20261228.txt`，以追加模式写入：

```txt
2026-12-28 10:00:00 >> 初始化完成！
2026-12-28 10:00:12 >> 正在使用网卡[Wi-Fi]扫描WiFi...
2026-12-28 10:00:20 >> 扫描完成！
```

- 每条记录格式为 `YYYY-MM-DD HH:MM:SS >> 消息内容`。
- GUI 日志区按消息类型着色（黑色普通、绿色成功、红色错误、橙色警告、蓝色免责声明），本地日志文件保存纯文本。
- 可通过日志追溯测试过程与异常原因。

---

*最后更新时间：2026-12-28*
