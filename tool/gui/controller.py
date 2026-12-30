# -*- coding: utf-8 -*-
"""
文件说明：GUI 业务控制器模块。
核心功能：管理设置、密码本选择、后台扫描与连接测试线程，并通过信号桥通知界面。
创建人：白恒aead
"""
from __future__ import annotations

import os
import threading
import time
from pathlib import Path
from typing import Any, Iterator

from PySide6.QtWidgets import QFileDialog, QWidget

from tool.config.settings import ProjectPaths, SettingsStore
from tool.core.errors import ConfigError, WiFiBackendError
from tool.core.logger import AppLogger
from tool.core.models import AppSettings, TestEvent, TestOutcome, resolve_security_selection
from tool.core.passwords import load_json_passwords, load_text_passwords
from tool.core.tester import ConnectionTester, TestControl
from tool.core.wifi_backend import (
    WiFiApi,
    get_interfaces,
    load_wifi_api,
)
from tool.gui.bridge import GuiBridge
from tool.gui.ui_main_window import Ui_MainWindow


class WiFiController:
    """GUI 业务控制器，负责协调核心服务与界面信号。

    属性：
        ui: 界面控件集合。
        bridge: 跨线程信号桥。
        logger: 应用日志器。
        paths: 项目路径集合。
        settings_store: 设置存储器。
        settings: 当前设置对象。
    """

    def __init__(
        self,
        ui: Ui_MainWindow,
        bridge: GuiBridge,
        logger: AppLogger,
        paths: ProjectPaths,
        settings_store: SettingsStore,
        settings: AppSettings,
        parent: QWidget,
    ) -> None:
        self.ui = ui
        self.bridge = bridge
        self.logger = logger
        self.paths = paths
        self.settings_store = settings_store
        self.settings = settings
        self._parent = parent
        self._api: WiFiApi | None = None
        self._interfaces: list[Any] = []
        self._scanned_profiles: dict[str, Any] = {}
        self._scanning = False
        self._testing = False
        self._control: TestControl | None = None

    def initialize_hardware(self) -> None:
        """加载无线后端并枚举无线网卡。"""
        try:
            api = load_wifi_api(allow_linux=True)
            interfaces = get_interfaces(api)
        except WiFiBackendError as exc:
            self.logger.log(f"[错误]初始化无线后端失败：{exc}\n\n", "red")
            self.bridge.show_error.emit("错误警告", f"初始化无线后端失败：{exc}")
            self.bridge.state_changed.emit("idle")
            return
        except Exception as exc:
            self.logger.log(f"[错误]获取无线网卡时发生未知错误 {exc}\n\n", "red")
            self.bridge.show_error.emit("错误警告", f"获取无线网卡时发生未知错误 {exc}")
            self.bridge.state_changed.emit("idle")
            return

        self._api = api
        self._interfaces = list(interfaces)
        count = len(self._interfaces)
        if count > 0:
            self.logger.log(f"已搜索到无线网卡（数量:{count}）\n")
            self.bridge.interfaces_ready.emit([iface.name() for iface in self._interfaces])
        else:
            self.bridge.show_warning.emit(
                "警告",
                "无法获取到无线网卡！\n请确保你的电脑拥有无线网卡再继续使用。",
            )
            self.logger.log("无法获取到无线网卡！\n请确保你的电脑拥有无线网卡才可继续使用。\n\n")
        self.bridge.state_changed.emit("idle")

    def initialize_password_file(self) -> None:
        """根据配置初始化当前密码本显示状态。"""
        raw_path = self.settings.pwd_txt_path
        if raw_path:
            resolved = self.paths.resolve_password_file(raw_path)
            if resolved.exists():
                self.bridge.password_changed.emit(resolved.name, str(resolved))
                return
        self.settings.pwd_txt_path = ""
        self.bridge.password_changed.emit("(无)", "")

    def change_password_file(self) -> bool:
        """弹出文件选择框更换密码本。

        返回：
            成功选择合法密码本返回 True，否则返回 False。
        """
        try:
            selected, _ = QFileDialog.getOpenFileName(
                self._parent,
                caption="选择密码本",
                dir=os.path.expanduser("."),
                filter="Text files (*.txt)",
            )
            if not selected:
                self.bridge.show_info.emit("提示", "未选择密码本")
                return False
            selected_path = Path(selected)
            suffix = selected_path.suffix.lower()
            if suffix == "":
                self.bridge.show_info.emit("提示", "未选择密码本")
                return False
            if suffix != ".txt":
                extension = suffix.lstrip(".")
                self.bridge.show_error.emit(
                    "选择密码本",
                    f"密码本类型错误！\n目前仅支持格式为[txt]的密码本\n您选择的密码本格式为[{extension}]",
                )
                return False
            self.settings.pwd_txt_path = selected
            self.bridge.password_changed.emit(selected_path.name, str(selected_path))
            return True
        except Exception as exc:
            self.bridge.show_error.emit("错误警告", f"选择密码本时发生未知错误 {exc}")
            return False

    def refresh_wifi(self) -> None:
        """启动后台扫描附近 WiFi。"""
        if self._scanning or self._testing:
            return
        if self._api is None or not self._interfaces:
            self.bridge.show_warning.emit(
                "警告",
                "无法获取到无线网卡！\n请确保你的电脑拥有无线网卡再继续使用。",
            )
            self.bridge.state_changed.emit("idle")
            return

        iface_index = self._resolve_interface_index()
        iface = self._interfaces[iface_index]
        self._scanning = True
        self.bridge.state_changed.emit("scanning")
        threading.Thread(target=self._scan_worker, args=(iface,), daemon=True).start()

    def _scan_worker(self, iface: Any) -> None:
        """后台执行扫描并整理去重后的结果。

        参数：
            iface: 无线网卡对象。
        """
        try:
            iface.scan()
            name = iface.name()
            self.logger.log(f"正在使用网卡[{name}]扫描WiFi...\n", "black")
            time.sleep(self.settings.scan_time)
            ap_list = iface.scan_results()

            dedup: dict[str, Any] = {}
            for network in ap_list:
                if network.ssid.replace(" ", "") != "":
                    dedup[network.ssid] = network
            ap_list = list(dedup.values())

            self._scanned_profiles = {data.ssid: data for data in ap_list}
            self.logger.log("扫描完成！\n", "black")
            ssids = [data.ssid for data in ap_list]
            self._scanning = False
            self.bridge.scan_finished.emit(ssids)
        except Exception as exc:
            if self._is_wlan_off_error(exc, iface):
                self.bridge.show_warning.emit(
                    "警告",
                    "你当前设备的WLAN未打开！请打开WLAN后再继续使用。",
                )
                self.logger.log(
                    "[警告]你当前设备的WLAN未打开！请打开WLAN后再继续使用。\n\n",
                    "orange",
                )
            else:
                self.bridge.show_error.emit("错误警告", f"扫描wifi时发生未知错误 {exc}")
                self.logger.log(f"[错误]扫描wifi时发生未知错误 {exc}\n\n", "red")
            self._scanning = False
        self.bridge.state_changed.emit("idle")

    def _is_wlan_off_error(self, exc: Exception, iface: Any) -> bool:
        """判断异常是否为 WLAN 未开启导致的空指针错误。

        参数：
            exc: 捕获到的异常。
            iface: 无线网卡对象。
        返回：
            是否属于 WLAN 未开启错误。
        """
        if not exc.args or str(exc.args[0]) != "NULL pointer access":
            return False
        if self._api is None:
            return False
        try:
            return iface.status() in (
                self._api.const.IFACE_DISCONNECTED,
                self._api.const.IFACE_INACTIVE,
            )
        except Exception:
            return False

    def start_test(self) -> None:
        """校验前置条件并启动后台连接测试线程。"""
        if self._testing or self._scanning:
            return

        while True:
            raw_path = self.settings.pwd_txt_path
            if raw_path and self.paths.resolve_password_file(raw_path).exists():
                break
            if not self.change_password_file():
                return

        if self.ui.cbo_wifi_name.currentIndex() == 0:
            self.bridge.show_info.emit("提示", "请先选择需要测试的wifi")
            self.logger.log("请先选择需要测试的wifi\n\n", "black")
            self.bridge.state_changed.emit("idle")
            return

        if self._api is None or not self._interfaces:
            self.bridge.show_warning.emit(
                "警告",
                "无法获取到无线网卡！\n请确保你的电脑拥有无线网卡再继续使用。",
            )
            self.bridge.state_changed.emit("idle")
            return

        iface = self._interfaces[self._resolve_interface_index()]
        ssid = self.ui.cbo_wifi_name.currentText()
        security = resolve_security_selection(
            self.ui.cbo_security_type.currentIndex(),
            self.ui.cbo_security_type.currentText(),
        )
        password_path = self.paths.resolve_password_file(self.settings.pwd_txt_path)
        dict_path = self.paths.pwd_dict_file
        scanned_profile = self._scanned_profiles.get(ssid)

        control = TestControl()
        self._control = control
        self._testing = True

        def on_event(event: TestEvent) -> None:
            self.bridge.test_event.emit(event)

        tester = ConnectionTester(
            self._api,
            iface,
            ssid,
            security,
            self.settings.connect_time,
            control,
            on_event,
            require_disconnected=True,
        )

        def candidates() -> Iterator[tuple[str, str]]:
            for password in load_json_passwords(dict_path, ssid):
                yield "dict", password
            for password in load_text_passwords(password_path):
                yield "txt", password

        def worker() -> None:
            outcome = TestOutcome.ERROR
            try:
                outcome = tester.run(candidates(), scanned_profile=scanned_profile)
            finally:
                self._testing = False
                self._control = None
            self.bridge.test_finished.emit(str(outcome))
            state = "stopped" if outcome == TestOutcome.STOPPED else "idle"
            self.bridge.state_changed.emit(state)

        self.bridge.state_changed.emit("testing")
        threading.Thread(target=worker, daemon=True).start()

    def toggle_pause(self) -> None:
        """切换测试的暂停/继续状态并记录日志。"""
        if not self._testing or self._control is None:
            return
        if self._control.paused:
            self._control.resume()
            self.logger.log("开始继续测试...")
            self.bridge.state_changed.emit("testing")
        else:
            self._control.pause()
            self.logger.log("正在尝试暂停测试...")
            self.bridge.state_changed.emit("paused")

    def stop_test(self) -> None:
        """请求停止当前测试。"""
        if not self._testing or self._control is None:
            return
        if self._control.stopped:
            return
        self._control.stop()
        self.logger.log("正在尝试终止测试...")

    def set_scan_time(self, value: float) -> None:
        """更新扫描时间设置。

        参数：
            value: 扫描等待秒数。
        """
        self.settings.scan_time = float(value)

    def set_connect_time(self, value: float) -> None:
        """更新连接间隔设置。

        参数：
            value: 连接等待秒数。
        """
        self.settings.connect_time = float(value)

    def finalize(self) -> None:
        """退出前回写配置。"""
        if self.settings.pwd_txt_path == "":
            self.settings.pwd_txt_path = "passwords.txt"
        try:
            self.settings_store.save(self.settings)
        except ConfigError as exc:
            self.logger.log(f"[警告]保存配置失败：{exc}\n", "orange")

    def _resolve_interface_index(self) -> int:
        """读取当前选择的无线网卡序号，非法时回退为 0。

        返回：
            有效的网卡序号。
        """
        index = self.ui.cbo_wnic.currentData()
        if not isinstance(index, int) or index < 0 or index >= len(self._interfaces):
            return 0
        return index


__all__ = ["WiFiController"]
