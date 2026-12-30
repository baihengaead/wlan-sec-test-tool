# -*- coding: utf-8 -*-
"""
文件说明：GUI 启动入口模块。
核心功能：创建 QApplication，处理单实例锁、合规声明输出、窗口生命周期与配置保存。
创建人：白恒aead
"""
from __future__ import annotations

import platform
import sys

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication, QMessageBox

from tool import APP_NAME
from tool.core.errors import WiFiBackendError
from tool.core.wifi_backend import get_interfaces, load_wifi_api
from tool.gui.main_window import MainWindow
from tool.system.mutex import create_instance_lock

INSTANCE_RUNNING_MESSAGE = (
    "应用程序的另一个实例已经在运行。\n(p.s.你当前的设备只有一个网卡，不支持多开！)"
)
COMPLIANCE_NOTICE = (
    "合规声明：本工具仅限用于学习研究、授权安全测试或你本人拥有并控制的无线网络检查。\n"
)


def _interface_count() -> int:
    """安全获取无线网卡数量，失败时按单网卡处理。

    返回：
        无线网卡数量，获取失败返回 0。
    """
    try:
        api = load_wifi_api(allow_linux=platform.system() == "Linux")
        return len(get_interfaces(api))
    except (WiFiBackendError, OSError):
        return 0


def _log_compliance_notice(window: MainWindow) -> None:
    """在主窗口日志区输出合规声明。

    参数：
        window: 主窗口对象。
    """
    window.logger.log(COMPLIANCE_NOTICE, "black")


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
        _log_compliance_notice(window)
        window.show()
        QTimer.singleShot(0, window.start_hardware)
        exit_code = app.exec()
        window.controller.finalize()
        return int(exit_code)
    finally:
        if lock is not None:
            lock.release()


__all__ = ["COMPLIANCE_NOTICE", "INSTANCE_RUNNING_MESSAGE", "main"]
