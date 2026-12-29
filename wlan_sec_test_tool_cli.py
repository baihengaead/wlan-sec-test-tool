# -*- coding: utf-8 -*-
"""
文件说明：无线网络安全测试工具 CLI 兼容薄入口。
核心功能：重导出 wlan_sec_test_tool.cli 公开接口并保留脚本直接运行方式。
创建人：白恒aead
"""
from __future__ import annotations

from wlan_sec_test_tool.cli.commands import (
    SOURCE_LABELS,
    cmd_interfaces,
    cmd_scan,
    cmd_shell,
    cmd_test,
    find_scanned_profile,
    split_shell_command,
    strip_matching_quotes,
)
from wlan_sec_test_tool.cli.main import main, run_cli_command
from wlan_sec_test_tool.cli.parser import (
    APP_VERSION,
    AUTHORIZED_TEST_COMMAND_EXAMPLE,
    ChineseArgumentParser,
    HELP_EPILOG,
    SECURITY_NOTICE,
    SHELL_HELP,
    build_parser,
)
from wlan_sec_test_tool.core.models import (
    DEFAULT_DICT_FILE,
    DEFAULT_PASSWORD_FILE,
    SECURITY_CHOICES,
)

__all__ = [
    "APP_VERSION",
    "AUTHORIZED_TEST_COMMAND_EXAMPLE",
    "ChineseArgumentParser",
    "DEFAULT_DICT_FILE",
    "DEFAULT_PASSWORD_FILE",
    "HELP_EPILOG",
    "SECURITY_CHOICES",
    "SECURITY_NOTICE",
    "SHELL_HELP",
    "SOURCE_LABELS",
    "build_parser",
    "cmd_interfaces",
    "cmd_scan",
    "cmd_shell",
    "cmd_test",
    "find_scanned_profile",
    "main",
    "run_cli_command",
    "split_shell_command",
    "strip_matching_quotes",
]

if __name__ == "__main__":
    raise SystemExit(main())
