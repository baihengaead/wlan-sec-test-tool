# -*- coding: utf-8 -*-
"""
文件说明：CLI 子命令实现模块。
核心功能：实现 interfaces、scan、test、shell 子命令，保持原有输出文案与退出码。
创建人：白恒aead
"""
from __future__ import annotations

import argparse
import platform
import shlex
import time
from pathlib import Path
from typing import Any, Iterator

from tool.cli.parser import (
    AUTHORIZED_TEST_COMMAND_EXAMPLE,
    SECURITY_NOTICE,
    SHELL_HELP,
)
from tool.config.settings import ProjectPaths
from tool.core.errors import AuthorizationError, TestingError
from tool.core.models import (
    DEFAULT_DICT_FILE,
    DEFAULT_PASSWORD_FILE,
    TestEvent,
    TestEventType,
    TestOutcome,
)
from tool.core.passwords import iter_password_candidates
from tool.core.tester import ConnectionTester, TestControl
from tool.core.wifi_backend import (
    clean_one_line,
    get_interfaces,
    load_wifi_api,
    network_bssid,
    network_security,
    network_ssid,
    scan_networks,
    select_interface,
)

SOURCE_LABELS = {"dict": "JSON 字典", "txt": "文本密码本"}


class _AttemptLimitReached(Exception):
    """内部信号异常：候选密码数量达到最大尝试次数。"""


def cmd_interfaces(args: argparse.Namespace) -> int:
    """列出无线网卡。

    参数：
        args: 解析后的命令行参数。
    返回：
        退出码。
    """
    api = load_wifi_api()
    interfaces = get_interfaces(api)
    for index, iface in enumerate(interfaces):
        print(f"[{index}] {clean_one_line(iface.name())}")
    return 0


def cmd_scan(args: argparse.Namespace) -> int:
    """扫描附近 Wi-Fi 网络并打印结果。

    参数：
        args: 解析后的命令行参数。
    返回：
        退出码。
    """
    api = load_wifi_api()
    iface = select_interface(get_interfaces(api), args.iface_index)
    print(f"正在使用无线网卡 [{args.iface_index}] {clean_one_line(iface.name())} 扫描 Wi-Fi ...")
    networks = scan_networks(iface, args.scan_time)
    if not networks:
        print("未扫描到 Wi-Fi 网络。")
        return 0

    seen_ssids: dict[str, int] = {}
    for index, network in enumerate(networks, 1):
        ssid = network_ssid(network)
        seen_ssids[ssid] = seen_ssids.get(ssid, 0) + 1
        bssid = network_bssid(network) or "-"
        print(f"{index:>3}. SSID={ssid}  BSSID={bssid}  安全类型={network_security(network)}")

    duplicates = sorted(ssid for ssid, count in seen_ssids.items() if ssid and count > 1)
    if duplicates:
        print("")
        print("警告：发现重复 SSID。测试前建议先通过 GUI 或人工方式确认目标网络：")
        for ssid in duplicates:
            print(f"  - {ssid}")
    return 0


def find_scanned_profile(networks: list[Any], ssid: str) -> Any | None:
    """从扫描结果中查找指定 SSID 的网络配置。

    参数：
        networks: 扫描结果网络对象列表。
        ssid: 目标 WiFi 名称。
    返回：
        匹配的网络对象，未找到时返回 None。
    """
    matches = [network for network in networks if getattr(network, "ssid", None) == ssid]
    if len(matches) > 1:
        print("警告：扫描结果中存在重复 SSID，将使用第一个匹配到的网络配置。")
    return matches[0] if matches else None


def _limited_candidates(
    candidates: Iterator[tuple[str, str]],
    max_attempts: int | None,
    limit_state: dict[str, bool],
) -> Iterator[tuple[str, str]]:
    """限制候选密码数量，超限时抛出内部信号异常。

    参数：
        candidates: 原始候选密码迭代器。
        max_attempts: 最大尝试次数，None 表示不限制。
        limit_state: 标记是否触发上限的状态字典。
    返回：
        受限后的候选密码迭代器。
    """
    attempts = 0
    for source, password in candidates:
        if max_attempts is not None and attempts >= max_attempts:
            limit_state["reached"] = True
            raise _AttemptLimitReached()
        attempts += 1
        yield source, password


def cmd_test(args: argparse.Namespace) -> int:
    """使用候选密码测试已授权的 Wi-Fi 网络。

    参数：
        args: 解析后的命令行参数。
    返回：
        退出码：0 成功，1 未发现可用密码，2 参数/运行错误，130 用户中断。
    """
    if not args.i_am_authorized:
        raise AuthorizationError(
            "拒绝运行：执行安全测试前必须传入 --i-am-authorized，表示你已获得目标网络所有者明确授权。禁止对未授权网络进行测试。\n"
            f"授权测试命令示例：{AUTHORIZED_TEST_COMMAND_EXAMPLE}"
        )

    print(SECURITY_NOTICE)
    print("")

    api = load_wifi_api()
    iface = select_interface(get_interfaces(api), args.iface_index)

    scanned_profile = None
    if api.system == "Windows" and args.security == "auto":
        print("正在扫描一次，用于识别目标网络安全类型 ...")
        scanned_profile = find_scanned_profile(scan_networks(iface, args.scan_time), args.ssid)
        if scanned_profile is None:
            print("警告：扫描时未找到目标 SSID，将回退为 WPA2PSK 配置。")

    print(
        f"正在使用无线网卡 [{args.iface_index}] {clean_one_line(iface.name())} "
        f"测试 SSID={clean_one_line(args.ssid)}。"
    )
    print("密码候选值不会输出到终端。")

    attempts = 0
    limit_state = {"reached": False}
    error_message = ""

    def on_event(event: TestEvent) -> None:
        nonlocal attempts, error_message
        if event.type == TestEventType.ATTEMPT_START:
            attempts = event.attempt
            label = SOURCE_LABELS.get(event.source, event.source)
            print(f"第 {event.attempt} 次尝试（来源：{label}）...")
        elif event.type == TestEventType.PASSED:
            print(f"测试成功：SSID={clean_one_line(args.ssid)} 接受了第 {event.attempt} 个候选密码。")
        elif event.type == TestEventType.FAILED:
            print(f"已完成 {event.attempt} 次尝试，未发现可成功连接的候选密码。")
        elif event.type == TestEventType.ERROR:
            error_message = event.message

    control = TestControl()
    tester = ConnectionTester(
        api,
        iface,
        args.ssid,
        args.security,
        args.connect_time,
        control,
        on_event,
        require_disconnected=False,
    )
    paths = ProjectPaths.discover()
    dict_path = Path(args.dict_file)
    if args.dict_file == DEFAULT_DICT_FILE:
        dict_path = paths.pwd_dict_file
    password_path = Path(args.password_file)
    if args.password_file == DEFAULT_PASSWORD_FILE:
        password_path = paths.root / DEFAULT_PASSWORD_FILE
    candidates = iter_password_candidates(
        dict_path,
        password_path,
        args.ssid,
    )
    limited = _limited_candidates(candidates, args.max_attempts, limit_state)

    try:
        outcome = tester.run(limited, scanned_profile=scanned_profile)
    except KeyboardInterrupt:
        print("")
        print("用户中断。")
        return 130
    finally:
        try:
            iface.disconnect()
        except Exception:
            pass

    if outcome == TestOutcome.SUCCESS:
        return 0
    if outcome == TestOutcome.STOPPED:
        return 1
    if outcome == TestOutcome.ERROR:
        if limit_state["reached"]:
            print(f"已达到 --max-attempts={args.max_attempts}，停止测试。")
            return 2
        raise TestingError(error_message)
    return 1


def strip_matching_quotes(value: str) -> str:
    """去除成对的首尾引号。

    参数：
        value: 原始参数文本。
    返回：
        去除引号后的文本。
    """
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        return value[1:-1]
    return value


def split_shell_command(line: str) -> list[str]:
    """解析长驻会话中的命令行文本。

    参数：
        line: 用户输入的命令行。
    返回：
        参数列表。
    """
    if platform.system() == "Windows":
        return [strip_matching_quotes(part) for part in shlex.split(line, posix=False)]
    return shlex.split(line, posix=True)


def cmd_shell(args: argparse.Namespace) -> int:
    """进入长驻 CLI 会话。

    参数：
        args: 解析后的命令行参数。
    返回：
        退出码。
    """
    from tool.cli.main import run_cli_command

    print(SECURITY_NOTICE)
    print("")
    print("已进入长驻 CLI 会话。输入 help 查看命令，输入 exit 退出。")
    print("")

    while True:
        try:
            line = input("wstt> ").strip()
        except EOFError:
            print("")
            print("已退出长驻 CLI 会话。")
            return 0
        except KeyboardInterrupt:
            print("")
            print("已取消当前输入。输入 exit 退出，或继续输入命令。")
            continue

        if not line:
            continue

        lowered = line.lower()
        if lowered in ("exit", "quit", "q"):
            print("已退出长驻 CLI 会话。")
            return 0
        if lowered in ("help", "?"):
            print(SHELL_HELP)
            continue
        if lowered in ("clear", "cls"):
            print("\n" * 80)
            continue

        try:
            command_args = split_shell_command(line)
        except ValueError as exc:
            print(f"命令解析错误：{exc}")
            continue

        if command_args and command_args[0] in ("wstt", "wlan-sec-test-tool-cli"):
            command_args = command_args[1:]

        if command_args and command_args[0] == "shell":
            print("已经在长驻 CLI 会话中。")
            continue

        try:
            exit_code = run_cli_command(command_args, default_to_shell=False)
        except SystemExit as exc:
            exit_code = exc.code if isinstance(exc.code, int) else 2
        except KeyboardInterrupt:
            print("")
            print("命令已被用户中断。")
            exit_code = 130
        except RuntimeError as exc:
            print(f"错误：{exc}")
            exit_code = 2

        if exit_code != 0:
            print(f"命令结束，退出码：{exit_code}")


__all__ = [
    "SOURCE_LABELS",
    "cmd_interfaces",
    "cmd_scan",
    "cmd_shell",
    "cmd_test",
    "find_scanned_profile",
    "split_shell_command",
    "strip_matching_quotes",
]
