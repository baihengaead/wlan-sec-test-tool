# -*- coding: utf-8 -*-
"""
文件说明：CLI 参数解析模块。
核心功能：构建中文帮助的参数解析器，定义安全测试说明与示例文案。
创建人：白恒aead
"""
from __future__ import annotations

import argparse
import sys

from wlan_sec_test_tool import __version__
from wlan_sec_test_tool.core.models import DEFAULT_DICT_FILE, DEFAULT_PASSWORD_FILE, SECURITY_CHOICES

APP_VERSION = __version__
SECURITY_NOTICE = """安全测试说明：
本工具仅允许用于学习研究、授权安全测试或你本人拥有并控制的无线网络安全检查。
严禁用于未授权网络访问、密码猜测、非法渗透测试、牟利、破坏或任何违反法律法规的行为。
测试前必须显式加入授权确认参数：--i-am-authorized
继续运行即表示你确认已经获得目标网络所有者的明确授权，并自行承担合规责任。"""
AUTHORIZED_TEST_COMMAND_EXAMPLE = (
    'wstt test --ssid "你的WiFi名称" --password-file passwords.txt --security WPA2PSK --i-am-authorized'
)
HELP_EPILOG = SECURITY_NOTICE + """

命令示例：
  wlan-sec-test-tool-cli
  wlan-sec-test-tool-cli shell
  wlan-sec-test-tool-cli interfaces
  wlan-sec-test-tool-cli scan --iface-index 0 --scan-time 8
  wlan-sec-test-tool-cli test --ssid "你的WiFi名称" --password-file passwords.txt --security WPA2PSK --i-am-authorized

短命令：
  wstt
  wstt scan --iface-index 0
"""
SHELL_HELP = """长驻 CLI 会话命令：
  help 或 ?                      显示本帮助
  interfaces                     列出无线网卡
  scan --iface-index 0           扫描附近 Wi-Fi
  test --ssid "你的WiFi名称" --password-file passwords.txt --security WPA2PSK --i-am-authorized
  clear                          清屏
  exit 或 quit                   退出会话

提示：
  也可以输入完整命令，例如：wstt scan --iface-index 0
  Windows 路径建议使用引号或正斜杠，例如："C:\\Users\\you\\passwords.txt" 或 C:/Users/you/passwords.txt
"""


class ChineseArgumentParser(argparse.ArgumentParser):
    """将 argparse 默认帮助和常见参数错误改为中文。"""

    def format_usage(self) -> str:
        return self._translate_help(super().format_usage())

    def format_help(self) -> str:
        return self._translate_help(super().format_help())

    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        self.exit(2, f"{self.prog}: 错误：{self._translate_error(message)}\n")

    @staticmethod
    def _translate_help(text: str) -> str:
        replacements = {
            "usage:": "用法:",
            "positional arguments:": "位置参数:",
            "options:": "选项:",
            "show this help message and exit": "显示帮助信息并退出",
            "show program's version number and exit": "显示程序版本并退出",
        }
        for source, target in replacements.items():
            text = text.replace(source, target)
        return text

    @staticmethod
    def _translate_error(message: str) -> str:
        replacements = {
            "the following arguments are required:": "缺少必填参数：",
            "invalid choice:": "无效选项：",
            "choose from": "可选值：",
            "argument": "参数",
            "expected one argument": "需要一个参数值",
        }
        for source, target in replacements.items():
            message = message.replace(source, target)
        return message


def positive_float(value: str) -> float:
    """校验并转换大于 0 的浮点数参数。

    参数：
        value: 命令行原始值。
    返回：
        正浮点数。
    异常：
        argparse.ArgumentTypeError: 数值非法时抛出。
    """
    number = float(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("数值必须大于 0")
    return number


def positive_int(value: str) -> int:
    """校验并转换大于 0 的整数参数。

    参数：
        value: 命令行原始值。
    返回：
        正整数。
    异常：
        argparse.ArgumentTypeError: 数值非法时抛出。
    """
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("数值必须大于 0")
    return number


def build_parser(default_to_shell: bool = True) -> argparse.ArgumentParser:
    """构建 CLI 参数解析器。

    参数：
        default_to_shell: 无子命令时是否默认进入长驻 CLI 会话。
    返回：
        参数解析器。
    """
    from wlan_sec_test_tool.cli.commands import cmd_interfaces, cmd_scan, cmd_shell, cmd_test

    parser = ChineseArgumentParser(
        prog="wlan-sec-test-tool-cli",
        description="Windows/macOS 无线网络安全测试命令行工具。仅限授权测试，禁止非法使用。",
        epilog=HELP_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {APP_VERSION}",
        help="显示程序版本并退出。",
    )
    if default_to_shell:
        parser.set_defaults(func=cmd_shell)
    subparsers = parser.add_subparsers(
        dest="command",
        required=not default_to_shell,
        parser_class=ChineseArgumentParser,
    )

    shell_parser = subparsers.add_parser(
        "shell",
        help="进入长驻 CLI 会话。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    shell_parser.set_defaults(func=cmd_shell)

    interfaces_parser = subparsers.add_parser(
        "interfaces",
        help="列出无线网卡。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    interfaces_parser.set_defaults(func=cmd_interfaces)

    scan_parser = subparsers.add_parser(
        "scan",
        help="扫描附近 Wi-Fi 网络。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    scan_parser.add_argument(
        "--iface-index", type=int, default=0, metavar="序号", help="无线网卡序号。默认：0。"
    )
    scan_parser.add_argument(
        "--scan-time",
        type=positive_float,
        default=8.0,
        metavar="秒数",
        help="扫描等待时间，单位秒。默认：8。",
    )
    scan_parser.set_defaults(func=cmd_scan)

    test_parser = subparsers.add_parser(
        "test",
        help="使用密码本测试已授权的 Wi-Fi 网络。",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    test_parser.add_argument("--ssid", required=True, metavar="SSID", help="目标 Wi-Fi 的 SSID。")
    test_parser.add_argument(
        "--password-file",
        default=DEFAULT_PASSWORD_FILE,
        metavar="路径",
        help=f"文本密码本路径。默认：{DEFAULT_PASSWORD_FILE}。",
    )
    test_parser.add_argument(
        "--dict-file",
        default=DEFAULT_DICT_FILE,
        metavar="路径",
        help=f"SSID JSON 密码字典路径。默认：{DEFAULT_DICT_FILE}。",
    )
    test_parser.add_argument(
        "--iface-index", type=int, default=0, metavar="序号", help="无线网卡序号。默认：0。"
    )
    test_parser.add_argument(
        "--security",
        choices=SECURITY_CHOICES,
        default="auto",
        metavar="类型",
        help="安全类型。默认：auto。",
    )
    test_parser.add_argument(
        "--scan-time",
        type=positive_float,
        default=8.0,
        metavar="秒数",
        help="Windows 自动识别安全类型时的扫描等待时间，单位秒。默认：8。",
    )
    test_parser.add_argument(
        "--connect-time",
        type=positive_float,
        default=3.0,
        metavar="秒数",
        help="每次连接尝试的等待时间，单位秒。默认：3。",
    )
    test_parser.add_argument(
        "--max-attempts",
        type=positive_int,
        metavar="次数",
        help="最多尝试的候选密码数量。",
    )
    test_parser.add_argument(
        "--i-am-authorized",
        action="store_true",
        help="必填确认：表示你已获得目标网络所有者明确授权。未提供时拒绝运行。",
    )
    test_parser.set_defaults(func=cmd_test)
    return parser


__all__ = [
    "APP_VERSION",
    "AUTHORIZED_TEST_COMMAND_EXAMPLE",
    "ChineseArgumentParser",
    "HELP_EPILOG",
    "SECURITY_NOTICE",
    "SHELL_HELP",
    "build_parser",
    "positive_float",
    "positive_int",
]
