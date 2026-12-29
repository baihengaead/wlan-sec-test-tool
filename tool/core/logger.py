# -*- coding: utf-8 -*-
"""
文件说明：应用日志模块。
核心功能：线程安全地写入按日归档日志文件，并向界面日志区推送消息。
创建人：白恒aead
"""
from __future__ import annotations

import datetime
import threading
from pathlib import Path
from typing import Callable

LogSink = Callable[[datetime.datetime, str, str], None]


class AppLogger:
    """应用日志器，负责日志文件落盘与界面回调分发。

    属性：
        log_dir: 日志目录路径。
    """

    def __init__(self, log_dir: Path) -> None:
        self.log_dir = Path(log_dir)
        self._lock = threading.Lock()
        self._sinks: list[LogSink] = []

    def add_sink(self, sink: LogSink) -> None:
        """注册界面日志回调。

        参数：
            sink: 回调函数，入参为时间、消息文本、颜色。
        """
        with self._lock:
            self._sinks.append(sink)

    def remove_sink(self, sink: LogSink) -> None:
        """移除界面日志回调。

        参数：
            sink: 需要移除的回调函数。
        """
        with self._lock:
            if sink in self._sinks:
                self._sinks.remove(sink)

    def log(self, message: str, color: str = "black") -> None:
        """写入一条日志。

        参数：
            message: 日志消息文本。
            color: 界面显示颜色，如 black、red、green、blue、orange。
        """
        now = datetime.datetime.now()
        line = now.strftime("%Y-%m-%d %H:%M:%S") + " >> " + message
        with self._lock:
            try:
                self.log_dir.mkdir(parents=True, exist_ok=True)
                log_file = self.log_dir / f"wifi_test_log_{now.strftime('%Y%m%d')}.txt"
                with log_file.open("a", encoding="utf-8") as file:
                    file.write(line)
            except OSError:
                # 日志落盘失败不应阻断测试主流程，界面仍可显示消息。
                pass
            sinks = tuple(self._sinks)
        for sink in sinks:
            try:
                sink(now, message, color)
            except Exception:
                # 单个界面回调异常不能影响其他订阅者。
                continue


__all__ = ["AppLogger", "LogSink"]
