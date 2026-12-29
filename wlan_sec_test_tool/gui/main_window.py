# -*- coding: utf-8 -*-
"""
文件说明：GUI 主窗口模块。
核心功能：初始化界面控件与状态机，渲染日志、状态徽章与提示框，衔接控制器信号。
创建人：白恒aead
"""
from __future__ import annotations

import html
from typing import Any

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QCloseEvent, QTextCursor
from PySide6.QtWidgets import QMainWindow, QMessageBox

from wlan_sec_test_tool.config.settings import ProjectPaths, SettingsStore
from wlan_sec_test_tool.core.logger import AppLogger
from wlan_sec_test_tool.core.models import TestEvent, TestEventType
from wlan_sec_test_tool.gui.bridge import GuiBridge
from wlan_sec_test_tool.gui.controller import WiFiController
from wlan_sec_test_tool.gui.ui_main_window import Ui_MainWindow

ALLOWED_LOG_COLORS = {"black", "red", "green", "blue", "orange"}

STATUS_CONFIG: dict[str, tuple[str, bool, str]] = {
    "idle": ("空闲", False, "就绪"),
    "scanning": ("扫描中", True, "正在扫描附近 WiFi ..."),
    "testing": ("测试中", True, "正在测试 WiFi 连接 ..."),
    "paused": ("已暂停", False, "测试已暂停"),
    "stopped": ("已停止", False, "测试已停止"),
}


class MainWindow(QMainWindow):
    """无线网络安全测试工具主窗口。

    属性：
        ui: 由 .ui 生成的界面控件集合。
        bridge: 跨线程信号桥。
        logger: 应用日志器。
        controller: GUI 业务控制器。
    """

    def __init__(self) -> None:
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.paths = ProjectPaths.from_cwd()
        self.paths.ensure_dirs()
        self.logger = AppLogger(self.paths.log_dir)
        self._pending_warnings: list[str] = []
        self.settings_store = SettingsStore(
            self.paths.config_file,
            on_warning=self._pending_warnings.append,
        )
        self.settings = self.settings_store.load()
        self.bridge = GuiBridge(self)

        self._status_timer = QTimer(self)
        self._status_timer.setInterval(450)
        self._status_timer.timeout.connect(self._tick_status)
        self._status_base = ""
        self._status_dots = 0
        self._has_interfaces = False

        self._init_controls()
        self.controller = WiFiController(
            self.ui,
            self.bridge,
            self.logger,
            self.paths,
            self.settings_store,
            self.settings,
            self,
        )
        self._connect_signals()
        self.logger.add_sink(self._on_logger_sink)

        for warning in self._pending_warnings:
            self.logger.log(f"[警告]{warning}\n", "orange")
        self._pending_warnings.clear()

        self.controller.initialize_password_file()
        self.logger.log("初始化完成！\n", "black")

    def _init_controls(self) -> None:
        """初始化控件选项与默认值。"""
        self.ui.cbo_wifi_name.addItem("——请选择——")
        self.ui.cbo_security_type.addItems(
            ["——自动——", "WPA", "WPAPSK", "WPA2", "WPA2PSK", "WPA3", "WPA3SAE", "OPEN"]
        )
        self.ui.cbo_security_type.setCurrentIndex(0)
        self.ui.dbl_scan_time.setValue(self.settings.scan_time)
        self.ui.dbl_connect_time.setValue(self.settings.connect_time)

        self.ui.cbo_wifi_name.setDisabled(True)
        self.ui.cbo_wnic.setDisabled(True)
        self.ui.btn_refresh_wifi.setDisabled(True)
        self.ui.btn_start.setDisabled(True)
        self.ui.btn_pause_or_resume.setDisabled(True)
        self.ui.btn_stop.setDisabled(True)
        self.ui.txt_log_msg_info.setReadOnly(True)

    def _connect_signals(self) -> None:
        """绑定界面控件与信号桥事件。"""
        self.ui.btn_change_pwd_file.clicked.connect(self.controller.change_password_file)
        self.ui.btn_refresh_wifi.clicked.connect(self.controller.refresh_wifi)
        self.ui.btn_start.clicked.connect(self.controller.start_test)
        self.ui.btn_pause_or_resume.clicked.connect(self.controller.toggle_pause)
        self.ui.btn_stop.clicked.connect(self.controller.stop_test)
        self.ui.dbl_scan_time.valueChanged.connect(self.controller.set_scan_time)
        self.ui.dbl_connect_time.valueChanged.connect(self.controller.set_connect_time)
        self.ui.btn_clear_log.clicked.connect(self.ui.txt_log_msg_info.clear)

        self.bridge.log_message.connect(self._append_log)
        self.bridge.interfaces_ready.connect(self._on_interfaces_ready)
        self.bridge.password_changed.connect(self._on_password_changed)
        self.bridge.scan_finished.connect(self._on_scan_finished)
        self.bridge.state_changed.connect(self._apply_state)
        self.bridge.test_event.connect(self._on_test_event)
        self.bridge.test_finished.connect(self._on_test_finished)
        self.bridge.show_info.connect(self._on_show_info)
        self.bridge.show_warning.connect(self._on_show_warning)
        self.bridge.show_error.connect(self._on_show_error)

    def start_hardware(self) -> None:
        """初始化无线硬件与网卡列表，由启动流程异步调用。"""
        self.controller.initialize_hardware()

    def _on_logger_sink(self, timestamp: Any, message: str, color: str) -> None:
        """日志器回调，将日志投递到主线程渲染。

        参数：
            timestamp: 日志时间。
            message: 日志文本。
            color: 日志颜色。
        """
        self.bridge.log_message.emit(timestamp, message, color)

    def _append_log(self, timestamp: Any, message: str, color: str) -> None:
        """向界面日志区追加一条带时间戳的彩色日志。

        参数：
            timestamp: 日志时间。
            message: 日志文本。
            color: 日志颜色。
        """
        safe_color = color if color in ALLOWED_LOG_COLORS else "black"
        safe_message = html.escape(str(message)).replace("\n", "<br/>")
        stamp = timestamp.strftime("%Y-%m-%d %H:%M:%S")
        cursor = self.ui.txt_log_msg_info.textCursor()
        cursor.movePosition(QTextCursor.MoveOperation.End)
        cursor.insertHtml(
            f"<span style='color:{safe_color};'>{stamp} &gt;&gt; {safe_message}</span><br/>"
        )
        self.ui.txt_log_msg_info.setTextCursor(cursor)
        self.ui.txt_log_msg_info.ensureCursorVisible()

    def _on_interfaces_ready(self, names: list[str]) -> None:
        """填充无线网卡下拉列表。

        参数：
            names: 无线网卡名称列表。
        """
        self.ui.cbo_wnic.clear()
        for index, name in enumerate(names):
            self.ui.cbo_wnic.addItem(str(name), index)
        self._has_interfaces = bool(names)
        self.statusBar().showMessage(f"已找到 {len(names)} 个无线网卡")

    def _on_password_changed(self, name: str, path: str) -> None:
        """更新密码本显示信息。

        参数：
            name: 密码本显示名称。
            path: 密码本完整路径，可能为空。
        """
        self.ui.lbl_using_pwd_file.setText(f"正在使用密码本：{name}")
        self.ui.lbl_using_pwd_file.setToolTip(path)
        self.statusBar().showMessage(f"当前密码本：{name}")

    def _on_scan_finished(self, ssids: list[str]) -> None:
        """将扫描结果写入 WiFi 下拉列表。

        参数：
            ssids: 扫描去重后的 SSID 列表。
        """
        self.ui.cbo_wifi_name.clear()
        self.ui.cbo_wifi_name.addItem("——请选择——")
        if ssids:
            self.ui.cbo_wifi_name.addItems([str(ssid) for ssid in ssids])
        self.ui.cbo_wifi_name.setCurrentIndex(0)
        self.statusBar().showMessage(f"扫描完成，发现 {len(ssids)} 个 WiFi")

    def _apply_state(self, state: str) -> None:
        """根据状态机更新控件可用性与状态徽章。

        参数：
            state: idle、scanning、testing、paused 或 stopped。
        """
        text, animated, status_text = STATUS_CONFIG.get(state, STATUS_CONFIG["idle"])
        config_widgets = [
            self.ui.cbo_wifi_name,
            self.ui.cbo_security_type,
            self.ui.cbo_wnic,
            self.ui.dbl_scan_time,
            self.ui.dbl_connect_time,
            self.ui.btn_change_pwd_file,
        ]
        config_enabled = state in ("idle", "stopped")
        for widget in config_widgets:
            widget.setEnabled(config_enabled)
        if state in ("idle", "stopped"):
            self.ui.cbo_wnic.setEnabled(self._has_interfaces)

        if state == "scanning":
            self.ui.cbo_wifi_name.clear()
            self.ui.cbo_wifi_name.addItem("——请选择——")
            self.ui.btn_refresh_wifi.setEnabled(False)
            self.ui.btn_start.setEnabled(False)
            self.ui.btn_pause_or_resume.setEnabled(False)
            self.ui.btn_stop.setEnabled(False)
            self.ui.btn_pause_or_resume.setText("暂停")
        elif state in ("idle", "stopped"):
            self.ui.btn_refresh_wifi.setEnabled(self._has_interfaces)
            self.ui.btn_start.setEnabled(self._has_interfaces)
            self.ui.btn_pause_or_resume.setEnabled(False)
            self.ui.btn_stop.setEnabled(False)
            self.ui.btn_pause_or_resume.setText("暂停")
        elif state in ("testing", "paused"):
            self.ui.btn_refresh_wifi.setEnabled(False)
            self.ui.btn_start.setEnabled(False)
            self.ui.btn_pause_or_resume.setEnabled(True)
            self.ui.btn_stop.setEnabled(True)
            self.ui.btn_pause_or_resume.setText("继续" if state == "paused" else "暂停")

        self._status_base = text
        self._status_dots = 0
        self._set_badge(state, text)
        if animated:
            if not self._status_timer.isActive():
                self._status_timer.start()
        else:
            self._status_timer.stop()
        self.statusBar().showMessage(status_text)

    def _set_badge(self, state: str, text: str) -> None:
        """更新状态徽章文本与动态属性样式。

        参数：
            state: 状态标识。
            text: 徽章文本。
        """
        label = self.ui.lbl_status
        label.setProperty("statusState", state)
        style = label.style()
        style.unpolish(label)
        style.polish(label)
        label.setText(text)
        label.update()

    def _tick_status(self) -> None:
        """推进忙碌状态文本的省略号动画。"""
        self._status_dots = self._status_dots % 3 + 1
        self.ui.lbl_status.setText(self._status_base + "." * self._status_dots)

    def _on_test_event(self, event: TestEvent) -> None:
        """将核心测试事件映射为界面日志与提示。

        参数：
            event: 连接测试事件。
        """
        event_type = event.type
        if event_type == TestEventType.DISCONNECTING:
            self.logger.log("正在断开现有连接...\n", "black")
        elif event_type == TestEventType.DISCONNECTED:
            self.logger.log("现有连接断开成功！\n\n", "black")
        elif event_type == TestEventType.DISCONNECT_FAILED:
            self.logger.log("[错误]现有连接断开失败！\n\n", "red")
        elif event_type == TestEventType.SOURCE_START:
            if event.source == "dict":
                self.logger.log(
                    f"发现密码字典中存在相同SSID：{event.ssid}，开始尝试连接...\n\n",
                    "black",
                )
            else:
                self.logger.log(f"开始尝试使用密码本连接WiFi[{event.ssid}]...\n\n", "black")
        elif event_type == TestEventType.ATTEMPT_START:
            prefix = "密码字典" if event.source == "dict" else "密码本"
            self.logger.log(
                f"[{prefix}] 第{event.source_attempt}次尝试密码：{event.password}\n",
                "black",
            )
            self.logger.log(
                f"正在进行第{event.source_attempt}次尝试...\n",
                "black",
            )
        elif event_type == TestEventType.ATTEMPT_SUCCESS:
            self.logger.log("测试连接成功\n\n", "green")
            self.logger.log(
                f"发现WiFi[{event.ssid}]密码存在安全风险，建议立即修改密码！\n\n",
                "red",
            )
        elif event_type == TestEventType.ATTEMPT_FAILED:
            self.logger.log("测试连接失败\n\n", "blue")
        elif event_type == TestEventType.PASSED:
            if event.source == "dict":
                self.logger.log(
                    f"测试完成：WiFi[{event.ssid}]存在安全风险，建议修改密码！\n",
                    "red",
                )
            else:
                self.logger.log(
                    f"测试完成：发现WiFi[{event.ssid}]密码存在安全风险，建议立即修改密码！\n",
                    "red",
                )
        elif event_type == TestEventType.SOURCE_DONE:
            if event.source == "dict":
                self.logger.log(
                    f"已尝试完密码字典中[{event.ssid}]的所有密码，未成功连接\n\n",
                    "red",
                )
        elif event_type == TestEventType.FAILED:
            self.logger.log(
                f"测试完成：暂未发现WiFi[{event.ssid}]密码存在安全风险，"
                "若你的WiFi长期未修改过密码，建议修改密码\n",
                "black",
            )
        elif event_type == TestEventType.PAUSED:
            message = "测试已暂停.\n" if event.source == "dict" else "连接已暂停.\n"
            self.logger.log(message, "orange")
        elif event_type == TestEventType.STOPPED:
            message = "测试已终止.\n" if event.source == "dict" else "连接已终止.\n"
            self.logger.log(message, "red")
        elif event_type == TestEventType.ERROR:
            self.logger.log(
                f"[错误]测试过程中发生未知错误 {event.message}\n\n",
                "red",
            )
            self.bridge.show_error.emit(
                "错误警告",
                f"测试过程中发生未知错误 {event.message}",
            )

    def _on_test_finished(self, outcome: str) -> None:
        """测试线程结束后的收尾处理。

        参数：
            outcome: 测试结果标识。
        """
        self.statusBar().showMessage(f"测试已结束（{outcome}）")

    def _on_show_info(self, title: str, message: str) -> None:
        """显示信息提示框。

        参数：
            title: 标题。
            message: 文本内容。
        """
        self._show_message(QMessageBox.Icon.Information, title, message)

    def _on_show_warning(self, title: str, message: str) -> None:
        """显示警告提示框。

        参数：
            title: 标题。
            message: 文本内容。
        """
        self._show_message(QMessageBox.Icon.Warning, title, message)

    def _on_show_error(self, title: str, message: str) -> None:
        """显示错误提示框。

        参数：
            title: 标题。
            message: 文本内容。
        """
        self._show_message(QMessageBox.Icon.Critical, title, message)

    def _show_message(self, icon: QMessageBox.Icon, title: str, message: str) -> None:
        """显示置顶消息框。

        参数：
            icon: 消息框图标类型。
            title: 标题。
            message: 文本内容。
        """
        box = QMessageBox(self)
        box.setWindowTitle(title)
        box.setText(message)
        box.setIcon(icon)
        box.setStandardButtons(QMessageBox.StandardButton.Ok)
        box.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
        box.exec()

    def closeEvent(self, event: QCloseEvent) -> None:
        """窗口关闭事件：尝试终止正在运行的测试。

        参数：
            event: 关闭事件对象。
        """
        self.controller.stop_test()
        super().closeEvent(event)


__all__ = ["ALLOWED_LOG_COLORS", "MainWindow", "STATUS_CONFIG"]
