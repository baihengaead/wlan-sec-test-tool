# -*- coding: utf-8 -*-
"""
文件说明：GUI 跨线程信号桥模块。
核心功能：定义主线程 QObject 信号，将工作线程的日志、状态与事件安全投递到界面线程。
创建人：白恒aead
"""
from __future__ import annotations

import datetime

from PySide6.QtCore import QObject, Signal


class GuiBridge(QObject):
    """GUI 信号桥，所有信号均在主线程接收。

    信号：
        log_message: 日志时间、消息文本、颜色。
        interfaces_ready: 可用无线网卡名称列表。
        password_changed: 密码本显示名称、完整路径。
        scan_finished: 扫描得到的 SSID 列表。
        state_changed: 界面状态标识。
        test_event: 连接测试事件对象。
        test_finished: 测试结果标识。
        show_info/show_warning/show_error: 提示框标题与消息。
    """

    log_message = Signal(object, str, str)
    interfaces_ready = Signal(list)
    password_changed = Signal(str, str)
    scan_finished = Signal(list)
    state_changed = Signal(str)
    test_event = Signal(object)
    test_finished = Signal(str)
    show_info = Signal(str, str)
    show_warning = Signal(str, str)
    show_error = Signal(str, str)


__all__ = ["GuiBridge"]
