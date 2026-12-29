# -*- coding: utf-8 -*-
"""
文件说明：密码本与密码字典加载模块。
核心功能：流式读取文本密码本与 SSID 定向 JSON 密码字典，统一校验与错误文案。
创建人：白恒aead
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterator

from wlan_sec_test_tool.core.errors import PasswordSourceError

MAX_JSON_DICT_BYTES = 20 * 1024 * 1024


def load_json_passwords(path: Path, ssid: str) -> Iterator[str]:
    """读取 JSON 密码字典中匹配指定 SSID 的密码。

    参数：
        path: 密码字典 JSON 文件路径。
        ssid: 目标 WiFi 名称。
    返回：
        密码字符串迭代器；文件不存在时为空迭代。
    异常：
        PasswordSourceError: 路径非法、文件过大或 JSON 格式错误时抛出。
    """
    path = Path(path)
    if not path.exists():
        return
    if not path.is_file():
        raise PasswordSourceError(f"密码字典路径不是文件：{path}")
    if path.stat().st_size > MAX_JSON_DICT_BYTES:
        raise PasswordSourceError(f"密码字典文件过大：{path}")

    try:
        with path.open("r", encoding="utf-8") as file:
            data = json.load(file)
    except (OSError, json.JSONDecodeError) as exc:
        if isinstance(exc, json.JSONDecodeError):
            raise PasswordSourceError(f"密码字典 JSON 格式无效：{path}") from exc
        raise PasswordSourceError(f"密码字典读取失败：{path}，{exc}") from exc
    if not isinstance(data, list):
        raise PasswordSourceError(f"密码字典 JSON 顶层必须是列表：{path}")

    for item in data:
        if not isinstance(item, dict):
            continue
        if item.get("ssid") != ssid:
            continue
        password = item.get("pwd")
        if isinstance(password, str) and password:
            yield password


def load_text_passwords(path: Path) -> Iterator[str]:
    """逐行读取文本密码本，忽略空白行。

    参数：
        path: 文本密码本路径。
    返回：
        密码字符串迭代器。
    异常：
        PasswordSourceError: 文件不存在、不是文件或读取失败时抛出。
    """
    path = Path(path)
    if not path.exists():
        raise PasswordSourceError(f"密码本不存在：{path}")
    if not path.is_file():
        raise PasswordSourceError(f"密码本路径不是文件：{path}")

    try:
        with path.open("r", encoding="utf-8", errors="ignore") as file:
            for line in file:
                password = line.strip()
                if password:
                    yield password
    except OSError as exc:
        raise PasswordSourceError(f"密码本读取失败：{path}，{exc}") from exc


def iter_password_candidates(
    dict_path: Path,
    password_path: Path,
    ssid: str,
) -> Iterator[tuple[str, str]]:
    """按先字典后密码本的顺序生成候选密码。

    参数：
        dict_path: JSON 密码字典路径。
        password_path: 文本密码本路径。
        ssid: 目标 WiFi 名称。
    返回：
        (来源标识, 密码) 迭代器，来源标识为 dict 或 txt。
    """
    for password in load_json_passwords(dict_path, ssid):
        yield "dict", password
    for password in load_text_passwords(password_path):
        yield "txt", password


__all__ = [
    "MAX_JSON_DICT_BYTES",
    "iter_password_candidates",
    "load_json_passwords",
    "load_text_passwords",
]
