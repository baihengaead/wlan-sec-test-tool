# -*- coding: utf-8 -*-
"""
文件说明：核心层统一异常定义。
核心功能：按授权、配置、密码源、无线后端、测试流程划分异常类型。
创建人：白恒aead
"""


class ToolError(RuntimeError):
    """工具统一异常基类，继承 RuntimeError 以兼容既有异常捕获行为。"""


class AuthorizationError(ToolError):
    """授权确认缺失或未通过时抛出的异常。"""


class ConfigError(ToolError):
    """配置读写异常。"""


class PasswordSourceError(ToolError):
    """密码本或密码字典读取异常。"""


class WiFiBackendError(ToolError):
    """无线后端加载或操作异常。"""


class TestingError(ToolError):
    """连接测试流程异常。"""


__all__ = [
    "ToolError",
    "AuthorizationError",
    "ConfigError",
    "PasswordSourceError",
    "WiFiBackendError",
    "TestingError",
]
