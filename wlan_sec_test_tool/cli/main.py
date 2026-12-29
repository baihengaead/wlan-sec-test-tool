# -*- coding: utf-8 -*-
"""
文件说明：CLI 入口模块。
核心功能：解析命令行、执行子命令并统一处理顶层错误输出。
创建人：白恒aead
"""
from __future__ import annotations

import sys

from wlan_sec_test_tool.cli.parser import build_parser


def run_cli_command(argv: list[str] | None = None, default_to_shell: bool = True) -> int:
    """解析并执行一条 CLI 命令。

    参数：
        argv: 命令行参数列表，默认取 sys.argv。
        default_to_shell: 无子命令时是否默认进入长驻 CLI 会话。
    返回：
        子命令返回的退出码。
    """
    parser = build_parser(default_to_shell=default_to_shell)
    args = parser.parse_args(argv)
    return int(args.func(args))


def main(argv: list[str] | None = None) -> int:
    """CLI 主入口。

    参数：
        argv: 命令行参数列表，默认取 sys.argv。
    返回：
        进程退出码。
    """
    try:
        return run_cli_command(argv, default_to_shell=True)
    except RuntimeError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2


__all__ = ["main", "run_cli_command"]
