# -*- coding: utf-8 -*-
"""
文件说明：CLI 单元测试。
核心功能：覆盖参数解析、中文帮助、授权校验、扫描输出、测试流程与退出码。
创建人：白恒aead
"""
from __future__ import annotations

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from wlan_sec_test_tool.cli.main import main, run_cli_command
from wlan_sec_test_tool.cli.parser import build_parser


class FakeConst:
    """无线后端常量替身。"""

    IFACE_DISCONNECTED = 0
    IFACE_CONNECTED = 3
    IFACE_INACTIVE = 4
    AUTH_ALG_OPEN = 0
    AKM_TYPE_NONE = 0
    AKM_TYPE_WPA2PSK = 4
    CIPHER_TYPE_CCMP = 0


class FakeProfile:
    """网络配置替身。"""

    def __init__(self) -> None:
        self.ssid = ""
        self.auth = 0
        self.akm = 4
        self.cipher = 0
        self.key = ""


class FakeNetwork:
    """扫描结果网络替身。"""

    def __init__(self, ssid: str) -> None:
        self.ssid = ssid
        self.bssid = "aa:bb:cc:dd:ee:ff"
        self.rssi = -50
        self.channel = 6
        self.auth = 0
        self.akm = [4]
        self.cipher = 0
        self.security = "WPA2"


class FakeIface:
    """无线网卡替身。"""

    def __init__(self, accepted: set[str] | None = None) -> None:
        self.accepted = accepted or set()
        self.status_value = 0
        self.networks = [FakeNetwork("demo"), FakeNetwork("demo"), FakeNetwork("other")]

    def name(self) -> str:
        return "wlan0"

    def scan(self) -> None:
        return None

    def scan_results(self) -> list[FakeNetwork]:
        return self.networks

    def disconnect(self) -> bool:
        self.status_value = 0
        return True

    def status(self) -> int:
        return self.status_value

    def remove_network_profile(self, profile: object) -> None:
        return None

    def add_network_profile(self, profile: FakeProfile) -> FakeProfile:
        return profile

    def connect(self, profile: FakeProfile) -> None:
        self.status_value = 3 if profile.key in self.accepted else 0


class FakeApi:
    """无线后端 API 替身。"""

    system = "Windows"
    const = FakeConst
    profile_cls = FakeProfile

    def __init__(self, iface: FakeIface) -> None:
        self._iface = iface

    def pywifi_cls(self):
        iface = self._iface

        class WiFi:
            def interfaces(self) -> list[FakeIface]:
                return [iface]

        return WiFi()


class ParserTests(unittest.TestCase):
    """参数解析器测试。"""

    def test_defaults(self) -> None:
        parser = build_parser(default_to_shell=False)
        args = parser.parse_args(["test", "--ssid", "demo"])
        self.assertEqual(args.ssid, "demo")
        self.assertEqual(args.password_file, "passwords.txt")
        self.assertEqual(args.dict_file, "dict/pwdict.json")
        self.assertEqual(args.iface_index, 0)
        self.assertEqual(args.scan_time, 8.0)
        self.assertEqual(args.connect_time, 3.0)
        self.assertEqual(args.security, "auto")
        self.assertFalse(args.i_am_authorized)
        self.assertIsNone(args.max_attempts)

    def test_help_is_chinese(self) -> None:
        out = io.StringIO()
        with redirect_stdout(out), self.assertRaises(SystemExit) as context:
            run_cli_command(["--help"])
        self.assertEqual(context.exception.code, 0)
        text = out.getvalue()
        self.assertIn("用法:", text)
        self.assertIn("选项:", text)
        self.assertIn("安全测试说明", text)
        self.assertIn("--i-am-authorized", text)

    def test_invalid_positive_float_exits_with_2(self) -> None:
        err = io.StringIO()
        with redirect_stderr(err), self.assertRaises(SystemExit) as context:
            run_cli_command(["scan", "--scan-time", "0"], default_to_shell=False)
        self.assertEqual(context.exception.code, 2)
        self.assertIn("数值必须大于 0", err.getvalue())


class CommandTests(unittest.TestCase):
    """子命令行为测试。"""

    def test_test_without_authorization_is_rejected(self) -> None:
        err = io.StringIO()
        with redirect_stderr(err):
            code = main(["test", "--ssid", "demo"])
        self.assertEqual(code, 2)
        self.assertIn("拒绝运行", err.getvalue())
        self.assertIn("--i-am-authorized", err.getvalue())

    def test_scan_prints_networks_and_duplicate_warning(self) -> None:
        iface = FakeIface()
        api = FakeApi(iface)
        out = io.StringIO()
        with (
            mock.patch("wlan_sec_test_tool.cli.commands.load_wifi_api", return_value=api),
            mock.patch("wlan_sec_test_tool.core.wifi_backend.time.sleep"),
            redirect_stdout(out),
        ):
            code = run_cli_command(
                ["scan", "--iface-index", "0", "--scan-time", "0.1"],
                default_to_shell=False,
            )
        self.assertEqual(code, 0)
        text = out.getvalue()
        self.assertIn("SSID=demo", text)
        self.assertIn("安全类型=WPA2", text)
        self.assertIn("警告：发现重复 SSID", text)
        self.assertIn("  - demo", text)

    def test_test_success_does_not_print_password(self) -> None:
        iface = FakeIface({"right"})
        api = FakeApi(iface)
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            password_file = root / "passwords.txt"
            password_file.write_text("wrong\nright\n", encoding="utf-8")
            out = io.StringIO()
            with (
                mock.patch("wlan_sec_test_tool.cli.commands.load_wifi_api", return_value=api),
                mock.patch("wlan_sec_test_tool.core.tester.time.sleep"),
                mock.patch("wlan_sec_test_tool.core.wifi_backend.time.sleep"),
                redirect_stdout(out),
            ):
                code = run_cli_command(
                    [
                        "test",
                        "--ssid",
                        "demo",
                        "--password-file",
                        str(password_file),
                        "--dict-file",
                        str(root / "missing.json"),
                        "--connect-time",
                        "0.1",
                        "--i-am-authorized",
                    ],
                    default_to_shell=False,
                )
        text = out.getvalue()
        self.assertEqual(code, 0)
        self.assertIn("第 1 次尝试（来源：文本密码本）...", text)
        self.assertIn("第 2 次尝试（来源：文本密码本）...", text)
        self.assertIn("测试成功：SSID=demo 接受了第 2 个候选密码。", text)
        self.assertNotIn("right", text)
        self.assertNotIn("wrong", text)

    def test_max_attempts_returns_code_2(self) -> None:
        iface = FakeIface()
        api = FakeApi(iface)
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            password_file = root / "passwords.txt"
            password_file.write_text("one\ntwo\n", encoding="utf-8")
            out = io.StringIO()
            with (
                mock.patch("wlan_sec_test_tool.cli.commands.load_wifi_api", return_value=api),
                mock.patch("wlan_sec_test_tool.core.tester.time.sleep"),
                mock.patch("wlan_sec_test_tool.core.wifi_backend.time.sleep"),
                redirect_stdout(out),
            ):
                code = run_cli_command(
                    [
                        "test",
                        "--ssid",
                        "demo",
                        "--password-file",
                        str(password_file),
                        "--dict-file",
                        str(root / "missing.json"),
                        "--max-attempts",
                        "1",
                        "--i-am-authorized",
                    ],
                    default_to_shell=False,
                )
        text = out.getvalue()
        self.assertEqual(code, 2)
        self.assertIn("第 1 次尝试", text)
        self.assertNotIn("第 2 次尝试", text)
        self.assertIn("已达到 --max-attempts=1，停止测试。", text)

    def test_missing_password_file_reports_error_with_code_2(self) -> None:
        iface = FakeIface()
        api = FakeApi(iface)
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            out = io.StringIO()
            err = io.StringIO()
            with (
                mock.patch("wlan_sec_test_tool.cli.commands.load_wifi_api", return_value=api),
                mock.patch("wlan_sec_test_tool.core.tester.time.sleep"),
                redirect_stdout(out),
                redirect_stderr(err),
            ):
                code = main(
                    [
                        "test",
                        "--ssid",
                        "demo",
                        "--password-file",
                        str(root / "missing.txt"),
                        "--dict-file",
                        str(root / "missing.json"),
                        "--i-am-authorized",
                    ]
                )
        self.assertEqual(code, 2)
        self.assertIn("错误：密码本不存在", err.getvalue())


if __name__ == "__main__":
    unittest.main()
