# -*- coding: utf-8 -*-
"""
文件说明：核心层数据模型定义。
核心功能：定义应用设置、测试事件、测试结果与安全类型等数据结构。
创建人：白恒aead
"""
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Any, Literal

SourceType = Literal["dict", "txt", ""]

SECURITY_CHOICES: tuple[str, ...] = (
    "auto",
    "WPA",
    "WPAPSK",
    "WPA2",
    "WPA2PSK",
    "WPA3",
    "WPA3SAE",
    "OPEN",
)

DEFAULT_SCAN_TIME = 8.0
DEFAULT_CONNECT_TIME = 3.0
DEFAULT_PASSWORD_FILE = "passwords.txt"
DEFAULT_DICT_FILE = "dict/pwdict.json"


@dataclass
class AppSettings:
    """应用设置模型，字段与 config/settings.json 保持一致。

    属性：
        scan_time: 扫描 WiFi 的等待时间，单位秒。
        connect_time: 每次连接尝试的等待时间，单位秒。
        pwd_txt_path: 文本密码本路径，支持相对项目根目录的路径。
    """

    scan_time: float = DEFAULT_SCAN_TIME
    connect_time: float = DEFAULT_CONNECT_TIME
    pwd_txt_path: str = DEFAULT_PASSWORD_FILE

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AppSettings":
        """从配置字典构建设置对象，缺失或非法字段回退默认值。

        参数：
            data: 读取自 settings.json 的字典。
        返回：
            归一化后的设置对象。
        """
        defaults = cls()
        scan_time = _to_positive_float(data.get("scan_time"), defaults.scan_time)
        connect_time = _to_positive_float(data.get("connect_time"), defaults.connect_time)
        pwd_path = data.get("pwd_txt_path")
        pwd_txt_path = pwd_path if isinstance(pwd_path, str) else defaults.pwd_txt_path
        return cls(scan_time=scan_time, connect_time=connect_time, pwd_txt_path=pwd_txt_path)

    def to_dict(self) -> dict[str, Any]:
        """转换为可写入 settings.json 的字典。"""
        return {
            "scan_time": self.scan_time,
            "connect_time": self.connect_time,
            "pwd_txt_path": self.pwd_txt_path,
        }


def resolve_security_selection(index: int, text: str) -> str:
    """将界面安全类型下拉选择转换为核心层安全类型标识。

    参数：
        index: 下拉框当前序号，0 表示自动识别。
        text: 下拉框当前文本。
    返回：
        安全类型标识，自动模式统一返回 auto。
    """
    normalized = text.strip()
    if index <= 0 or normalized in ("auto", "——自动——"):
        return "auto"
    return normalized


def _to_positive_float(value: Any, default: float) -> float:
    """将配置值转为正浮点数，非法时返回默认值。

    参数：
        value: 原始配置值。
        default: 回退默认值。
    返回：
        规范化后的浮点值。
    """
    try:
        number = float(value)
    except (TypeError, ValueError):
        return default
    if number <= 0:
        return default
    return number


class TestEventType(StrEnum):
    """连接测试过程中向调用方推送的事件类型。"""

    DISCONNECTING = "disconnecting"
    DISCONNECTED = "disconnected"
    DISCONNECT_FAILED = "disconnect_failed"
    SOURCE_START = "source_start"
    SOURCE_DONE = "source_done"
    ATTEMPT_START = "attempt_start"
    ATTEMPT_SUCCESS = "attempt_success"
    ATTEMPT_FAILED = "attempt_failed"
    PASSED = "passed"
    FAILED = "failed"
    PAUSED = "paused"
    STOPPED = "stopped"
    ERROR = "error"


@dataclass(frozen=True)
class TestEvent:
    """连接测试事件。

    属性：
        type: 事件类型。
        source: 候选密码来源，dict 表示 JSON 字典，txt 表示文本密码本。
        attempt: 全局尝试序号（从 1 开始）。
        source_attempt: 当前来源内的尝试序号（从 1 开始）。
        ssid: 目标 WiFi 名称。
        password: 当前尝试的密码，仅用于内部界面日志，CLI 不应输出。
        message: 附加错误或提示信息。
    """

    type: TestEventType
    source: SourceType = ""
    attempt: int = 0
    source_attempt: int = 0
    ssid: str = ""
    password: str = ""
    message: str = ""


class TestOutcome(StrEnum):
    """连接测试最终结果。"""

    SUCCESS = "success"
    FAILED = "failed"
    STOPPED = "stopped"
    ERROR = "error"


__all__ = [
    "AppSettings",
    "DEFAULT_CONNECT_TIME",
    "DEFAULT_DICT_FILE",
    "DEFAULT_PASSWORD_FILE",
    "DEFAULT_SCAN_TIME",
    "SECURITY_CHOICES",
    "SourceType",
    "resolve_security_selection",
    "TestEvent",
    "TestEventType",
    "TestOutcome",
]
