# 常见问题与故障排查

> 使用前的合规要求与法律声明请参阅 [COMPLIANCE.md](COMPLIANCE.md)。

---

## 1. 提示「无法获取到无线网卡」

- 确认设备已安装无线网卡且驱动正常。
- 确认系统已识别网卡（Windows 可在「设备管理器」中查看，macOS 可通过 `networksetup -listallhardwareports` 查看）。
- 部分 USB 无线网卡需要切换到支持扫描 / 连接模式的驱动。

## 2. 提示「你当前设备的 WLAN 未打开」

GUI 扫描时若底层返回 `NULL pointer access` 且网卡处于 `IFACE_DISCONNECTED` / `IFACE_INACTIVE` 状态，会弹出此警告。请先在系统设置中开启 WLAN 后重新扫描。

## 3. 扫描不到 WiFi 或结果不全

- 适当增大「扫描时间(s)」/ `--scan-time`（默认 8 秒），不同网卡完成扫描所需时间不同。
- 确保未开启飞行模式，且系统未禁用无线网卡。
- macOS 主动扫描依赖 CoreWLAN；若未授予定位服务权限，可能回退到 `system_profiler` 导致信息有限。

## 4. 连接总是失败、成功率低

- 先单独测试网卡扫描与连接的最佳延时，再设置「连接间隔(s)」/ `--connect-time`（默认 3 秒）。延时过短会导致连接尚未建立就判定失败，过长则会拖慢整体进度。
- 检查「安全类型」是否选择正确；不确定时使用「自动」或 `--security auto`（macOS 直接调用 `networksetup`，Windows 会自动扫描识别）。
- 若存在多个同名 SSID，扫描结果会有重复警告，GUI 按 SSID 去重取首项，CLI 使用第一个匹配的网络配置，请确认目标网络。

## 5. CLI 提示「拒绝运行：执行安全测试前必须传入 --i-am-authorized」

这是授权确认约束，不是错误。仅在你已获得目标网络所有者明确授权时，添加 `--i-am-authorized` 参数，详见 [CLI 使用文档](CLI.md#参数详解)。

## 6. 「更换密码本」提示密码本类型错误

GUI 目前仅支持 `.txt` 格式的文本密码本，每行一个密码。JSON 密码字典应放置在 `dict/pwdict.json`，格式见 [文件格式说明](FILE_FORMATS.md#密码字典dictpwdictjson)。

## 7. CLI 提示「密码字典文件过大」或「密码字典 JSON 格式无效」

- JSON 字典上限为 `20 MB`。
- 顶层必须是数组，元素为含 `ssid` 与 `pwd` 的对象，注意不要有多余逗号或尾随逗号。

## 8. Windows 路径包含空格导致参数解析异常

使用引号包裹路径，或改用正斜杠：

```bash
wstt test --ssid "你的WiFi名称" --password-file "C:\Users\you\passwords.txt" --i-am-authorized
```

## 9. 单网卡无法同时打开多个程序

这是刻意设计：当检测到仅有 1 个无线网卡时，程序通过互斥锁 / 文件锁限制单实例运行，避免网卡争用。多开并发需至少 2 个可正常工作的无线网卡，详见 [GUI 使用文档](GUI.md#多开并发)。

## 10. Linux 下无法使用 CLI

CLI 当前仅支持 Windows 与 macOS，Linux 下请使用 GUI 入口（`python wlan_sec_test_tool.py` 或 `python -m wlan_sec_test_tool`），详见 [平台支持与依赖说明](PLATFORMS.md#入口支持情况)。

## 11. 关于 macOS 的 airport 命令

macOS 14 起 `airport` 已废弃、macOS 15 起移除，项目已改用内置 `wlan_sec_test_tool/backend/macos.py`（兼容入口 `wifi_macos.py`，CoreWLAN 主动扫描 + `system_profiler` 备用 + `networksetup` 连接），无需 pywifi。建议执行 `pip install -e ".[macos]"` 安装 `pyobjc-framework-CoreWLAN` 以获得更完整的扫描结果。

## 12. 配置未保存

GUI 的 `config/settings.json` 在程序正常退出时写回。若强制结束进程，本次调整的延时设置可能丢失，可重新在界面中设置。

## 13. 启动时弹出免责声明并打开浏览器

这是内置的合规提醒：选择「确定」表示已阅读并接受声明，程序会打开《刑法》与《网络安全法》页面；选择「关闭」将直接退出。完整声明见 [COMPLIANCE.md](COMPLIANCE.md)。

---

*最后更新时间：2026-12-28*
