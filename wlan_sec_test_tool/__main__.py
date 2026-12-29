# -*- coding: utf-8 -*-
"""
文件说明：包级程序入口。
核心功能：支持通过 python -m wlan_sec_test_tool 启动 GUI。
创建人：白恒aead
"""
from __future__ import annotations

from wlan_sec_test_tool.gui.app import main

if __name__ == "__main__":
    raise SystemExit(main())
