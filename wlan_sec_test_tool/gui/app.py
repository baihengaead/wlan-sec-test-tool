# -*- coding: utf-8 -*-
"""
文件说明：GUI 启动入口模块。
核心功能：创建 QApplication，处理单实例锁、合规声明确认、窗口生命周期与配置保存。
创建人：白恒aead
"""
from __future__ import annotations

import platform
import sys

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication, QMessageBox

from wlan_sec_test_tool import APP_NAME
from wlan_sec_test_tool.core.wifi_backend import get_interfaces, load_wifi_api
from wlan_sec_test_tool.gui.main_window import MainWindow
from wlan_sec_test_tool.system.mutex import create_instance_lock

INSTANCE_RUNNING_MESSAGE = (
    "应用程序的另一个实例已经在运行。\n(p.s.你当前的设备只有一个网卡，不支持多开！)"
)
COMPLIANCE_TEXT = """本工具仅限用于学习研究、授权安全测试或你本人拥有并控制的无线网络检查。
严禁用于未授权网络访问、密码猜测、非法渗透测试、牟利、破坏或任何违反法律法规的行为。

继续使用即表示你已阅读并同意相关合规声明，并自行承担全部责任。"""


def _interface_count() -> int:
    """安全获取无线网卡数量，失败时按单网卡处理。

    返回：
        无线网卡数量，获取失败返回 0。
    """
    try:
        api = load_wifi_api(allow_linux=platform.system() == "Linux")
        return len(get_interfaces(api))
    except Exception:
        return 0


def confirm_compliance(parent: MainWindow) -> bool:
    """展示合规声明确认对话框。

    参数：
        parent: 主窗口对象。
    返回：
        用户同意返回 True，关闭或取消返回 False。
    """
    parent.logger.log(
        "合规声明：本工具仅限用于学习研究、授权安全测试或你本人拥有并控制的无线网络检查。\n",
        "black",
    )
    box = QMessageBox(parent)
    box.setWindowTitle("合规与法律声明")
    box.setIcon(QMessageBox.Icon.Information)
    box.setText(COMPLIANCE_TEXT)
    box.setStandardButtons(QMessageBox.StandardButton.Ok | QMessageBox.StandardButton.Cancel)
    ok_button = box.button(QMessageBox.StandardButton.Ok)
    cancel_button = box.button(QMessageBox.StandardButton.Cancel)
    if ok_button is not None:
        ok_button.setText("我已阅读并同意")
    if cancel_button is not None:
        cancel_button.setText("关闭")
    box.setDefaultButton(QMessageBox.StandardButton.Cancel)
    box.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
    if box.exec() == QMessageBox.StandardButton.Ok:
        return True
    parent.logger.log("用户未同意合规声明，程序退出。\n", "orange")
    return False


def _show_instance_running_message() -> None:
    """提示已有实例正在运行。"""
    box = QMessageBox()
    box.setWindowTitle(APP_NAME)
    box.setText(INSTANCE_RUNNING_MESSAGE)
    box.setIcon(QMessageBox.Icon.Information)
    box.setStandardButtons(QMessageBox.StandardButton.Ok)
    box.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, True)
    box.exec()


def main(argv: list[str] | None = None) -> int:
    """GUI 主入口。

    参数：
        argv: 命令行参数列表，默认取 sys.argv。
    返回：
        进程退出码。
    """
    app = QApplication(sys.argv if argv is None else argv)
    system = platform.system()
    if system not in ("Windows", "Linux", "Darwin"):
        QMessageBox.critical(None, APP_NAME, f"当前系统为 {system}, 暂不支持")
        return 1

    lock = None
    if _interface_count() <= 1:
        lock = create_instance_lock(system)
        if not lock.acquire():
            _show_instance_running_message()
            return 0

    window: MainWindow | None = None
    try:
        window = MainWindow()
        if not confirm_compliance(window):
            return 0
        window.show()
        QTimer.singleShot(0, window.start_hardware)
        exit_code = app.exec()
        window.controller.finalize()
        return int(exit_code)
    finally:
        if lock is not None:
            lock.release()


__all__ = ["COMPLIANCE_TEXT", "INSTANCE_RUNNING_MESSAGE", "confirm_compliance", "main"]
