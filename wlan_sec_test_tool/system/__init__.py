# -*- coding: utf-8 -*-
"""
文件说明：系统能力子包入口。
核心功能：导出跨平台单实例锁接口。
创建人：白恒aead
"""
from wlan_sec_test_tool.system.mutex import (
    MACOS_LOCK_FILE,
    MUTEX_NAME,
    POSIX_LOCK_FILE,
    SingleInstanceLock,
    create_instance_lock,
)

__all__ = [
    "MACOS_LOCK_FILE",
    "MUTEX_NAME",
    "POSIX_LOCK_FILE",
    "SingleInstanceLock",
    "create_instance_lock",
]
