# -*- coding: utf-8 -*-
"""
文件说明：CLI 包级入口。
核心功能：支持通过 python -m wlan_sec_test_tool.cli 启动命令行工具。
创建人：白恒aead
"""
from __future__ import annotations

from wlan_sec_test_tool.cli.main import main

if __name__ == "__main__":
    raise SystemExit(main())
