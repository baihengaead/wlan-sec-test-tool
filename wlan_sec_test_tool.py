# -*- coding: utf-8 -*-
"""
文件说明：无线网络安全测试工具 GUI 兼容薄入口。
核心功能：调用 wlan_sec_test_tool.gui.app.main 启动图形界面，兼容既有运行命令。
创建人：白恒aead
"""
from __future__ import annotations

from wlan_sec_test_tool.gui.app import main

__all__ = ["main"]

if __name__ == "__main__":
    raise SystemExit(main())
