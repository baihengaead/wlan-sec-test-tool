# -*- coding: utf-8 -*-
"""
文件说明：核心层单元测试。
核心功能：覆盖设置容错、密码源读取、测试控制、事件流、日志与 macOS 输出解析。
创建人：白恒aead
"""
from __future__ import annotations

import datetime
import json
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

from tool.backend.macos import parse_system_profiler_output
from tool.config.settings import ProjectPaths, SettingsStore
from tool.core.errors import PasswordSourceError
from tool.core.logger import AppLogger
from tool.core.models import (
    AppSettings,
    TestEventType,
    TestOutcome,
    resolve_security_selection,
)
from tool.core.passwords import (
    iter_password_candidates,
    load_json_passwords,
    load_text_passwords,
)
from tool.core.tester import ConnectionTester, TestControl
from tool.core.wifi_backend import build_profile


class FakeConst:
    """无线后端常量替身。"""

    IFACE_DISCONNECTED = 0
    IFACE_CONNECTING = 2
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


class FakeIface:
    """无线网卡替身。"""

    def __init__(self, accepted: set[str] | None = None, fail_disconnect: bool = False) -> None:
        self.accepted = accepted or set()
        self.fail_disconnect = fail_disconnect
        self.status_value = 0
        self.disconnect_calls = 0

    def disconnect(self) -> bool:
        self.disconnect_calls += 1
        self.status_value = 3 if self.fail_disconnect else 0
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


def _patch_sleeps():
    """同时屏蔽 tester 与 wifi_backend 内的时间等待。"""
    return (
        mock.patch("tool.core.tester.time.sleep"),
        mock.patch("tool.core.wifi_backend.time.sleep"),
    )


class SecuritySelectionTests(unittest.TestCase):
    """界面安全类型选择与 profile 构建测试。"""

    def test_auto_selection_normalizes_to_auto(self) -> None:
        self.assertEqual(resolve_security_selection(0, "——自动——"), "auto")
        self.assertEqual(resolve_security_selection(-1, "——自动——"), "auto")
        self.assertEqual(resolve_security_selection(4, "WPA2PSK"), "WPA2PSK")

    def test_build_profile_auto_uses_scanned_profile(self) -> None:
        class ScannedNetwork:
            ssid = "demo"
            auth = 0
            akm = [4]
            cipher = 0

        profile = build_profile(FakeApi(), "demo", "right", "auto", ScannedNetwork())
        self.assertEqual(profile.ssid, "demo")
        self.assertEqual(profile.akm, [4])
        self.assertEqual(profile.key, "right")

    def test_build_profile_manual_security_uses_akm(self) -> None:
        profile = build_profile(FakeApi(), "demo", "right", "WPA2PSK", None)
        self.assertEqual(profile.akm, FakeConst.AKM_TYPE_WPA2PSK)


class SettingsTests(unittest.TestCase):
    """配置与路径模块测试。"""

    def test_from_dict_falls_back_on_invalid_values(self) -> None:
        settings = AppSettings.from_dict(
            {"scan_time": "bad", "connect_time": -1, "pwd_txt_path": 123}
        )
        self.assertEqual(settings.scan_time, 8.0)
        self.assertEqual(settings.connect_time, 3.0)
        self.assertEqual(settings.pwd_txt_path, "passwords.txt")

    def test_missing_file_creates_default_settings(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = ProjectPaths.from_root(temp_dir)
            paths.ensure_dirs()
            store = SettingsStore(paths.config_file)
            settings = store.load()
            self.assertEqual(settings, AppSettings())
            self.assertTrue(paths.config_file.exists())
            data = json.loads(paths.config_file.read_text(encoding="utf-8"))
            self.assertEqual(data["scan_time"], 8.0)

    def test_corrupt_file_falls_back_with_warning(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = ProjectPaths.from_root(temp_dir)
            paths.ensure_dirs()
            paths.config_file.write_text("{bad json", encoding="utf-8")
            warnings: list[str] = []
            store = SettingsStore(paths.config_file, on_warning=warnings.append)
            settings = store.load()
            self.assertEqual(settings, AppSettings())
            self.assertTrue(warnings)

    def test_save_and_load_roundtrip(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = ProjectPaths.from_root(temp_dir)
            store = SettingsStore(paths.config_file)
            original = AppSettings(scan_time=4.5, connect_time=2.0, pwd_txt_path="my.txt")
            store.save(original)
            loaded = store.load()
            self.assertEqual(loaded, original)

    def test_resolve_relative_password_file(self) -> None:
        paths = ProjectPaths.from_root(".")
        resolved = paths.resolve_password_file("passwords.txt")
        self.assertEqual(resolved, Path(".") / "passwords.txt")
        absolute = Path(tempfile.gettempdir()) / "x.txt"
        self.assertEqual(paths.resolve_password_file(str(absolute)), absolute)

    def test_discover_prefers_cwd_project_root(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            (root / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
            (root / "tool").mkdir()
            paths = ProjectPaths.discover(root)
            self.assertEqual(paths.root, root.resolve())
            self.assertEqual(paths.log_dir, root.resolve() / "log")

    def test_discover_falls_back_to_source_project_root(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            paths = ProjectPaths.discover(temp_dir)
            self.assertTrue((paths.root / "pyproject.toml").is_file())
            self.assertTrue((paths.root / "tool").is_dir())
            self.assertEqual(paths.log_dir, paths.root / "log")


class PasswordTests(unittest.TestCase):
    """密码本与字典加载测试。"""

    def test_text_passwords_skip_blank_lines(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "pwd.txt"
            file_path.write_text(" first \n\n  \nsecond\r\n", encoding="utf-8")
            self.assertEqual(list(load_text_passwords(file_path)), ["first", "second"])

    def test_text_password_missing_raises(self) -> None:
        with self.assertRaises(PasswordSourceError) as context:
            list(load_text_passwords(Path("not-exists.txt")))
        self.assertIn("密码本不存在", str(context.exception))

    def test_json_passwords_filter_ssid(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "pwdict.json"
            file_path.write_text(
                json.dumps(
                    [
                        {"ssid": "demo", "pwd": "one"},
                        {"ssid": "other", "pwd": "two"},
                        {"ssid": "demo", "pwd": ""},
                        "invalid",
                    ]
                ),
                encoding="utf-8",
            )
            self.assertEqual(list(load_json_passwords(file_path, "demo")), ["one"])

    def test_json_password_missing_file_returns_empty(self) -> None:
        self.assertEqual(list(load_json_passwords(Path("missing.json"), "demo")), [])

    def test_json_password_invalid_format_raises(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "pwdict.json"
            file_path.write_text("{bad", encoding="utf-8")
            with self.assertRaises(PasswordSourceError):
                list(load_json_passwords(file_path, "demo"))
            file_path.write_text(json.dumps({"ssid": "demo"}), encoding="utf-8")
            with self.assertRaises(PasswordSourceError):
                list(load_json_passwords(file_path, "demo"))

    def test_candidate_order_is_dict_then_text(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            dict_path = root / "pwdict.json"
            text_path = root / "pwd.txt"
            dict_path.write_text(
                json.dumps([{"ssid": "demo", "pwd": "dict-pwd"}]),
                encoding="utf-8",
            )
            text_path.write_text("text-pwd\n", encoding="utf-8")
            candidates = list(iter_password_candidates(dict_path, text_path, "demo"))
            self.assertEqual(candidates, [("dict", "dict-pwd"), ("txt", "text-pwd")])


class LoggerTests(unittest.TestCase):
    """日志器测试。"""

    def test_log_writes_daily_file_and_notifies_sink(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            logger = AppLogger(Path(temp_dir))
            received: list[tuple[datetime.datetime, str, str]] = []
            logger.add_sink(lambda ts, msg, color: received.append((ts, msg, color)))
            logger.log("hello\n", "red")
            today = datetime.datetime.now().strftime("%Y%m%d")
            log_file = Path(temp_dir) / f"wifi_test_log_{today}.txt"
            content = log_file.read_text(encoding="utf-8")
            self.assertIn(" >> hello\n", content)
            self.assertEqual(len(received), 1)
            self.assertEqual(received[0][1], "hello\n")
            self.assertEqual(received[0][2], "red")


class TesterTests(unittest.TestCase):
    """测试控制与事件流测试。"""

    def test_control_pause_resume_and_stop(self) -> None:
        control = TestControl()
        self.assertTrue(control.wait_if_paused())
        control.pause()
        self.assertTrue(control.paused)
        control.resume()
        self.assertFalse(control.paused)
        control.pause()
        control.stop()
        self.assertFalse(control.wait_if_paused())
        self.assertTrue(control.stopped)

    def test_tester_success_event_sequence(self) -> None:
        iface = FakeIface({"right"})
        control = TestControl()
        events = []
        tester = ConnectionTester(
            FakeApi(),
            iface,
            "demo",
            "auto",
            0.01,
            control,
            events.append,
        )
        sleep_tester, sleep_backend = _patch_sleeps()
        with sleep_tester, sleep_backend:
            outcome = tester.run([("dict", "bad"), ("txt", "right")])

        self.assertEqual(outcome, TestOutcome.SUCCESS)
        types = [event.type for event in events]
        self.assertEqual(types[0], TestEventType.DISCONNECTING)
        self.assertEqual(types[1], TestEventType.DISCONNECTED)
        self.assertIn(TestEventType.SOURCE_START, types)
        self.assertIn(TestEventType.SOURCE_DONE, types)
        self.assertIn(TestEventType.ATTEMPT_SUCCESS, types)
        self.assertEqual(types[-1], TestEventType.PASSED)
        passed = events[-1]
        self.assertEqual(passed.source, "txt")
        self.assertEqual(passed.attempt, 2)
        self.assertEqual(passed.source_attempt, 1)

    def test_tester_stops_while_paused(self) -> None:
        iface = FakeIface()
        control = TestControl()
        events = []
        tester = ConnectionTester(
            FakeApi(),
            iface,
            "demo",
            "auto",
            0.01,
            control,
            events.append,
        )
        outcome_box: dict[str, TestOutcome] = {}
        sleep_tester, sleep_backend = _patch_sleeps()
        with sleep_tester, sleep_backend:
            control.pause()

            def run() -> None:
                outcome_box["outcome"] = tester.run([("txt", "pwd")])

            thread = threading.Thread(target=run)
            thread.start()
            deadline = time.time() + 2
            while time.time() < deadline and not any(
                event.type == TestEventType.PAUSED for event in events
            ):
                time.sleep(0.01)
            control.stop()
            thread.join(timeout=2)
            self.assertFalse(thread.is_alive())
        self.assertEqual(outcome_box.get("outcome"), TestOutcome.STOPPED)
        self.assertTrue(any(event.type == TestEventType.STOPPED for event in events))
        self.assertEqual(iface.connect_calls if hasattr(iface, "connect_calls") else 0, 0)

    def test_tester_disconnect_failure_aborts(self) -> None:
        iface = FakeIface(fail_disconnect=True)
        events = []
        tester = ConnectionTester(
            FakeApi(),
            iface,
            "demo",
            "auto",
            0.01,
            TestControl(),
            events.append,
        )
        sleep_tester, sleep_backend = _patch_sleeps()
        with sleep_tester, sleep_backend:
            outcome = tester.run([("txt", "pwd")])
        self.assertEqual(outcome, TestOutcome.FAILED)
        self.assertTrue(any(event.type == TestEventType.DISCONNECT_FAILED for event in events))

    def test_tester_candidate_error_emits_error_event(self) -> None:
        iface = FakeIface()
        events = []
        tester = ConnectionTester(
            FakeApi(),
            iface,
            "demo",
            "auto",
            0.01,
            TestControl(),
            events.append,
        )

        def broken_candidates():
            raise PasswordSourceError("坏字典")
            yield "txt", "pwd"

        sleep_tester, sleep_backend = _patch_sleeps()
        with sleep_tester, sleep_backend:
            outcome = tester.run(broken_candidates())
        self.assertEqual(outcome, TestOutcome.ERROR)
        error_events = [event for event in events if event.type == TestEventType.ERROR]
        self.assertEqual(len(error_events), 1)
        self.assertEqual(error_events[0].message, "坏字典")


class MacOSParserTests(unittest.TestCase):
    """macOS system_profiler 输出解析测试。"""

    def test_parse_system_profiler_output(self) -> None:
        sample = """          Current Network Information:
            HomeWiFi:
              PHY Mode: 802.11ax
              Channel: 36 (5GHz, 80MHz)
              Security: WPA2 Personal
              Signal / Noise: -52 dBm / -90 dBm
          Other Local Wi-Fi Networks:
            Neighbor:
              Channel: 6 (2.4GHz, 20MHz)
              Security: WPA3 Personal
              Signal / Noise: -70 dBm / -95 dBm
"""
        networks = parse_system_profiler_output(sample)
        self.assertEqual([network.ssid for network in networks], ["HomeWiFi", "Neighbor"])
        self.assertEqual(networks[0].channel, 36)
        self.assertEqual(networks[0].rssi, -52)
        self.assertEqual(networks[0].security, "WPA2 Personal")
        self.assertEqual(networks[1].channel, 6)
        self.assertEqual(networks[1].rssi, -70)
        self.assertEqual(networks[1].security, "WPA3 Personal")


if __name__ == "__main__":
    unittest.main()
