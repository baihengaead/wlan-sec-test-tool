# -*- coding: utf-8 -*-
"""
文件说明：连接测试服务模块。
核心功能：提供可暂停/停止的测试控制与事件化连接测试流程，供 GUI 与 CLI 复用。
创建人：白恒aead
"""
from __future__ import annotations

import threading
import time
from typing import Any, Callable, Iterable

from wlan_sec_test_tool.core.models import (
    SourceType,
    TestEvent,
    TestEventType,
    TestOutcome,
)
from wlan_sec_test_tool.core.wifi_backend import WiFiApi, connect_once


class TestControl:
    """连接测试暂停/继续/停止控制器。"""

    def __init__(self) -> None:
        self._condition = threading.Condition()
        self._paused = False
        self._stopped = False

    @property
    def paused(self) -> bool:
        """当前是否处于暂停状态。"""
        with self._condition:
            return self._paused

    @property
    def stopped(self) -> bool:
        """当前是否已请求停止。"""
        with self._condition:
            return self._stopped

    def reset(self) -> None:
        """重置为初始运行状态并唤醒等待线程。"""
        with self._condition:
            self._paused = False
            self._stopped = False
            self._condition.notify_all()

    def pause(self) -> None:
        """请求暂停测试并唤醒等待线程以响应状态变化。"""
        with self._condition:
            self._paused = True
            self._condition.notify_all()

    def resume(self) -> None:
        """继续已暂停的测试。"""
        with self._condition:
            self._paused = False
            self._condition.notify_all()

    def toggle_pause(self) -> bool:
        """切换暂停/继续状态。

        返回：
            切换后的暂停状态，True 表示已暂停。
        """
        with self._condition:
            self._paused = not self._paused
            self._condition.notify_all()
            return self._paused

    def stop(self) -> None:
        """请求停止测试并取消暂停状态。"""
        with self._condition:
            self._stopped = True
            self._paused = False
            self._condition.notify_all()

    def wait_if_paused(self) -> bool:
        """若处于暂停状态则阻塞等待。

        返回：
            True 表示可继续执行，False 表示已被停止。
        """
        with self._condition:
            while self._paused and not self._stopped:
                self._condition.wait()
            return not self._stopped


class ConnectionTester:
    """连接测试执行器，按候选密码顺序尝试连接并推送测试事件。

    属性：
        api: 平台无线后端 API。
        iface: 无线网卡对象。
        ssid: 目标 WiFi 名称。
        security: 安全类型。
        connect_time: 每次连接等待秒数。
        control: 暂停/停止控制器。
    """

    def __init__(
        self,
        api: WiFiApi,
        iface: Any,
        ssid: str,
        security: str,
        connect_time: float,
        control: TestControl,
        on_event: Callable[[TestEvent], None],
        *,
        require_disconnected: bool = True,
    ) -> None:
        self.api = api
        self.iface = iface
        self.ssid = ssid
        self.security = security
        self.connect_time = connect_time
        self.control = control
        self.on_event = on_event
        self.require_disconnected = require_disconnected
        self._scanned_profile: Any | None = None

    def run(
        self,
        candidates: Iterable[tuple[SourceType, str]],
        *,
        scanned_profile: Any | None = None,
    ) -> TestOutcome:
        """执行连接测试。

        参数：
            candidates: (来源标识, 密码) 迭代器。
            scanned_profile: 扫描阶段获取的目标网络配置对象。
        返回：
            测试最终结果。
        """
        self._scanned_profile = scanned_profile
        prepared = self._prepare_connection()
        if prepared is not None:
            return prepared

        current_source: SourceType = ""
        attempts = 0
        source_attempts = 0
        try:
            for source, password in candidates:
                if source != current_source:
                    if current_source:
                        self._emit(
                            TestEventType.SOURCE_DONE,
                            source=current_source,
                            attempt=attempts,
                            source_attempt=source_attempts,
                        )
                    current_source = source
                    source_attempts = 0
                    self._emit(
                        TestEventType.SOURCE_START,
                        source=current_source,
                        attempt=attempts,
                    )

                if self.control.paused:
                    self._emit(
                        TestEventType.PAUSED,
                        source=current_source,
                        attempt=attempts,
                        source_attempt=source_attempts,
                    )
                if not self.control.wait_if_paused() or self.control.stopped:
                    self._emit(
                        TestEventType.STOPPED,
                        source=current_source,
                        attempt=attempts,
                        source_attempt=source_attempts,
                    )
                    return TestOutcome.STOPPED

                attempts += 1
                source_attempts += 1
                self._emit(
                    TestEventType.ATTEMPT_START,
                    source=current_source,
                    attempt=attempts,
                    source_attempt=source_attempts,
                    password=password,
                )
                try:
                    connected = connect_once(
                        self.api,
                        self.iface,
                        self.ssid,
                        password,
                        self.security,
                        self.connect_time,
                        self._scanned_profile,
                    )
                except Exception as exc:
                    self._emit(
                        TestEventType.ERROR,
                        source=current_source,
                        attempt=attempts,
                        source_attempt=source_attempts,
                        password=password,
                        message=str(exc),
                    )
                    return TestOutcome.ERROR

                if connected:
                    self._emit(
                        TestEventType.ATTEMPT_SUCCESS,
                        source=current_source,
                        attempt=attempts,
                        source_attempt=source_attempts,
                        password=password,
                    )
                    self._safe_disconnect()
                    self._emit(
                        TestEventType.PASSED,
                        source=current_source,
                        attempt=attempts,
                        source_attempt=source_attempts,
                        password=password,
                    )
                    return TestOutcome.SUCCESS

                self._emit(
                    TestEventType.ATTEMPT_FAILED,
                    source=current_source,
                    attempt=attempts,
                    source_attempt=source_attempts,
                    password=password,
                )

            if current_source:
                self._emit(
                    TestEventType.SOURCE_DONE,
                    source=current_source,
                    attempt=attempts,
                    source_attempt=source_attempts,
                )
            self._emit(TestEventType.FAILED, attempt=attempts)
            return TestOutcome.FAILED
        except Exception as exc:
            self._emit(TestEventType.ERROR, attempt=attempts, message=str(exc))
            return TestOutcome.ERROR

    def _prepare_connection(self) -> TestOutcome | None:
        """断开现有连接并检查状态。

        返回：
            无法继续时返回失败结果，否则返回 None。
        """
        self._emit(TestEventType.DISCONNECTING)
        try:
            self.iface.disconnect()
        except Exception as exc:
            self._emit(TestEventType.ERROR, message=str(exc))
            return TestOutcome.ERROR
        time.sleep(1)
        try:
            status = self.iface.status()
        except Exception as exc:
            self._emit(TestEventType.ERROR, message=str(exc))
            return TestOutcome.ERROR

        disconnected = status in (
            self.api.const.IFACE_DISCONNECTED,
            self.api.const.IFACE_INACTIVE,
        )
        if disconnected:
            self._emit(TestEventType.DISCONNECTED)
            return None

        self._emit(TestEventType.DISCONNECT_FAILED)
        if self.require_disconnected:
            return TestOutcome.FAILED
        return None

    def _safe_disconnect(self) -> None:
        """忽略异常地断开当前连接。"""
        try:
            self.iface.disconnect()
        except Exception:
            pass

    def _emit(self, event_type: TestEventType, **kwargs: Any) -> None:
        """构造并推送测试事件。

        参数：
            event_type: 事件类型。
            kwargs: 事件附加字段。
        """
        self.on_event(TestEvent(event_type=event_type, ssid=self.ssid, **kwargs))


__all__ = ["ConnectionTester", "TestControl"]
