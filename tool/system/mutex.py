# -*- coding: utf-8 -*-
"""
文件说明：跨平台单实例锁模块。
核心功能：在 Windows 使用命名互斥量、在 POSIX 使用文件锁限制单网卡设备多开。
创建人：白恒aead
"""
from __future__ import annotations

import ctypes
import os
from typing import Any

MUTEX_NAME = "Global/wifi_crack_tool_mutex"
POSIX_LOCK_FILE = "/tmp/wifi_crack_tool.lock"
MACOS_LOCK_FILE = "/tmp/wifi_crack_tool_macos.lock"
ERROR_ALREADY_EXISTS = 183


class _WindowsMutexBackend:
    """Windows 命名互斥量锁实现。"""

    def __init__(self, name: str) -> None:
        self._name = name
        self._handle: Any = None
        self._mode = ""
        self._kernel32: Any = None

    def acquire(self) -> bool:
        """尝试获取命名互斥量。"""
        try:
            import win32api
            import win32event
            import win32security
        except ImportError:
            return self._acquire_ctypes()

        security_attributes = win32security.SECURITY_ATTRIBUTES()
        security_attributes.bInheritHandle = False
        handle = win32event.CreateMutex(security_attributes, False, self._name)
        last_error = win32api.GetLastError()
        if last_error == ERROR_ALREADY_EXISTS:
            win32api.CloseHandle(handle)
            return False
        if last_error != 0:
            win32api.CloseHandle(handle)
            raise ctypes.WinError(last_error)
        self._handle = handle
        self._mode = "pywin32"
        return True

    def _acquire_ctypes(self) -> bool:
        """在缺少 pywin32 时使用 ctypes 创建命名互斥量。"""
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        handle = kernel32.CreateMutexW(None, False, self._name)
        if not handle:
            raise ctypes.WinError(ctypes.get_last_error())
        last_error = ctypes.get_last_error()
        if last_error == ERROR_ALREADY_EXISTS:
            kernel32.CloseHandle(handle)
            return False
        if last_error != 0:
            kernel32.CloseHandle(handle)
            raise ctypes.WinError(last_error)
        self._handle = handle
        self._mode = "ctypes"
        self._kernel32 = kernel32
        return True

    def release(self) -> None:
        """释放命名互斥量句柄，可重复调用。"""
        if self._handle is None:
            return
        try:
            if self._mode == "pywin32":
                import win32api

                win32api.CloseHandle(self._handle)
            else:
                self._kernel32.CloseHandle(self._handle)
        except Exception:
            pass
        finally:
            self._handle = None


class _PosixLockBackend:
    """POSIX 文件锁实现。"""

    def __init__(self, path: str) -> None:
        self._path = path
        self._fd: int | None = None

    def acquire(self) -> bool:
        """尝试对锁文件加排他非阻塞锁。"""
        try:
            import fcntl
        except ImportError:
            return False
        try:
            fd = os.open(self._path, os.O_RDWR | os.O_CREAT, 0o600)
        except OSError:
            return False
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            os.close(fd)
            return False
        self._fd = fd
        return True

    def release(self) -> None:
        """释放文件锁并清理锁文件，可重复调用。"""
        if self._fd is None:
            return
        try:
            import fcntl

            fcntl.flock(self._fd, fcntl.LOCK_UN)
        except Exception:
            pass
        try:
            os.close(self._fd)
        except OSError:
            pass
        self._fd = None
        try:
            os.remove(self._path)
        except OSError:
            pass


class SingleInstanceLock:
    """单实例锁门面，屏蔽平台差异并提供幂等释放。

    属性：
        name: Windows 互斥量名称。
        lock_file: POSIX 锁文件路径。
    """

    def __init__(self, name: str = MUTEX_NAME, lock_file: str = POSIX_LOCK_FILE) -> None:
        self.name = name
        self.lock_file = lock_file
        self._acquired = False
        if os.name == "nt":
            self._backend: Any = _WindowsMutexBackend(name)
        else:
            self._backend = _PosixLockBackend(lock_file)

    @property
    def acquired(self) -> bool:
        """当前是否已持有锁。"""
        return self._acquired

    def acquire(self) -> bool:
        """尝试获取单实例锁。

        返回：
            True 表示获取成功，False 表示已有实例持有锁。
        """
        if self._acquired:
            return True
        if self._backend.acquire():
            self._acquired = True
            return True
        return False

    def release(self) -> None:
        """释放单实例锁，重复调用安全。"""
        if not self._acquired:
            return
        self._backend.release()
        self._acquired = False


def create_instance_lock(system: str) -> SingleInstanceLock:
    """按操作系统创建单实例锁。

    参数：
        system: platform.system() 返回的系统名称。
    返回：
        单实例锁对象。
    """
    lock_file = MACOS_LOCK_FILE if system == "Darwin" else POSIX_LOCK_FILE
    return SingleInstanceLock(MUTEX_NAME, lock_file)


__all__ = [
    "MACOS_LOCK_FILE",
    "MUTEX_NAME",
    "POSIX_LOCK_FILE",
    "SingleInstanceLock",
    "create_instance_lock",
]
