# -*- coding: utf-8 -*-
"""
文件说明：无线后端抽象与通用操作模块。
核心功能：按平台加载无线后端，提供网卡枚举、扫描、profile 构建与单次连接原语。
创建人：白恒aead
"""
from __future__ import annotations

import platform
import time
from dataclasses import dataclass
from typing import Any

from wlan_sec_test_tool.core.errors import WiFiBackendError


@dataclass(frozen=True)
class WiFiApi:
    """平台无线后端 API 集合。

    属性：
        system: 操作系统名称。
        const: 常量模块，兼容 pywifi.const。
        pywifi_cls: 无线管理类。
        profile_cls: 网络配置类。
    """

    system: str
    const: Any
    pywifi_cls: Any
    profile_cls: Any


def load_wifi_api(*, allow_linux: bool = False) -> WiFiApi:
    """按当前操作系统加载无线后端。

    参数：
        allow_linux: 是否允许在 Linux 上使用 pywifi 后端，CLI 保持原限制为 False。
    返回：
        WiFiApi 实例。
    异常：
        WiFiBackendError: 当前系统不支持或缺少依赖时抛出。
    """
    system = platform.system()
    if system == "Darwin":
        try:
            from wlan_sec_test_tool.backend.macos import MacOSConst, MacOSProfile, MacOSWiFi
        except ImportError as exc:
            raise WiFiBackendError("缺少 macOS Wi-Fi 后端模块：wifi_macos.py。") from exc

        return WiFiApi(
            system=system,
            const=MacOSConst,
            pywifi_cls=MacOSWiFi,
            profile_cls=MacOSProfile,
        )

    if system == "Windows":
        try:
            from pywifi import Profile, PyWiFi, const
        except ImportError as exc:
            raise WiFiBackendError(
                '缺少依赖：pywifi。请先安装 Windows 平台依赖：pip install -e ".[win]"'
            ) from exc

        return WiFiApi(system=system, const=const, pywifi_cls=PyWiFi, profile_cls=Profile)

    if system == "Linux" and allow_linux:
        try:
            from pywifi import Profile, PyWiFi, const
        except ImportError as exc:
            raise WiFiBackendError(
                '缺少依赖：pywifi。请先安装 Linux 平台依赖：pip install -e ".[linux]"'
            ) from exc

        return WiFiApi(system=system, const=const, pywifi_cls=PyWiFi, profile_cls=Profile)

    raise WiFiBackendError(f"当前系统暂不支持 CLI：{system}。目前仅支持 Windows 和 macOS。")


def get_interfaces(api: WiFiApi) -> list[Any]:
    """获取当前设备的无线网卡列表。

    参数：
        api: 平台无线后端 API。
    返回：
        无线网卡对象列表。
    异常：
        WiFiBackendError: 未找到无线网卡时抛出。
    """
    interfaces = api.pywifi_cls().interfaces()
    if not interfaces:
        raise WiFiBackendError("未找到无线网卡。")
    return interfaces


def select_interface(interfaces: list[Any], index: int) -> Any:
    """按序号选择无线网卡。

    参数：
        interfaces: 无线网卡列表。
        index: 无线网卡序号。
    返回：
        选中的无线网卡对象。
    异常：
        WiFiBackendError: 序号越界时抛出。
    """
    if index < 0 or index >= len(interfaces):
        raise WiFiBackendError(f"无线网卡序号无效：{index}。可用范围：0..{len(interfaces) - 1}。")
    return interfaces[index]


def clean_one_line(value: Any) -> str:
    """将文本中的换行转义为可见字符，避免终端输出错乱。

    参数：
        value: 任意可转为字符串的值。
    返回：
        单行文本。
    """
    return str(value).replace("\r", "\\r").replace("\n", "\\n")


def network_ssid(network: Any) -> str:
    """提取网络对象的 SSID 单行文本。"""
    return clean_one_line(getattr(network, "ssid", ""))


def network_bssid(network: Any) -> str:
    """提取网络对象的 BSSID 单行文本。"""
    return clean_one_line(getattr(network, "bssid", ""))


def network_security(network: Any) -> str:
    """提取网络对象的安全类型描述文本。

    参数：
        network: 扫描结果网络对象。
    返回：
        安全类型描述文本。
    """
    if hasattr(network, "security"):
        return clean_one_line(getattr(network, "security"))
    akm = getattr(network, "akm", None)
    cipher = getattr(network, "cipher", None)
    return clean_one_line(f"akm={akm}, cipher={cipher}")


def scan_networks(iface: Any, scan_time: float) -> list[Any]:
    """触发扫描并在等待后返回扫描结果。

    参数：
        iface: 无线网卡对象。
        scan_time: 扫描等待秒数。
    返回：
        扫描结果列表。
    """
    iface.scan()
    time.sleep(scan_time)
    return list(iface.scan_results())


def _akm_fallback(api: WiFiApi, security: str) -> Any:
    """通过常量属性回退解析 AKM 值。

    参数：
        api: 平台无线后端 API。
        security: 安全类型文本。
    返回：
        AKM 枚举值。
    """
    none_value = getattr(api.const, "AKM_TYPE_NONE", 0)
    fallback = {
        "WPA": getattr(api.const, "AKM_TYPE_WPA", none_value),
        "WPAPSK": getattr(api.const, "AKM_TYPE_WPAPSK", none_value),
        "WPA2": getattr(api.const, "AKM_TYPE_WPA2", none_value),
        "WPA2PSK": getattr(api.const, "AKM_TYPE_WPA2PSK", none_value),
        "WPA3": getattr(api.const, "AKM_TYPE_WPA3", none_value),
        "WPA3SAE": getattr(api.const, "AKM_TYPE_WPA3SAE", none_value),
    }
    return fallback.get(security, none_value)


def resolve_akm_value(api: WiFiApi, security: str) -> Any:
    """将安全类型文本解析为平台 AKM 值。

    参数：
        api: 平台无线后端 API。
        security: 安全类型文本，auto 回退 WPA2PSK。
    返回：
        AKM 枚举值。
    """
    none_value = getattr(api.const, "AKM_TYPE_NONE", 0)
    if security == "auto":
        return getattr(api.const, "AKM_TYPE_WPA2PSK", none_value)
    if security == "OPEN":
        return none_value

    if api.system == "Windows":
        try:
            from pywifi import _wifiutil_win

            return _wifiutil_win.akm_str_to_value_dict.get(security, none_value)
        except Exception:
            return _akm_fallback(api, security)
    if api.system == "Linux":
        try:
            from pywifi import _wifiutil_linux

            return _wifiutil_linux.display_str_to_key.get(security, none_value)
        except Exception:
            return _akm_fallback(api, security)
    return _akm_fallback(api, security)


def build_profile(
    api: WiFiApi,
    ssid: str,
    password: str,
    security: str,
    scanned_profile: Any | None,
) -> Any:
    """构建连接所需的网络配置对象。

    参数：
        api: 平台无线后端 API。
        ssid: 目标 WiFi 名称。
        password: 待测试密码。
        security: 安全类型，auto 且存在扫描配置时沿用扫描结果。
        scanned_profile: 扫描阶段获取的网络配置对象。
    返回：
        网络配置对象。
    """
    profile = api.profile_cls()
    if security == "auto" and scanned_profile is not None:
        profile.ssid = getattr(scanned_profile, "ssid", ssid) or ssid
        profile.auth = getattr(scanned_profile, "auth", getattr(api.const, "AUTH_ALG_OPEN", 0))
        profile.akm = getattr(
            scanned_profile,
            "akm",
            getattr(api.const, "AKM_TYPE_WPA2PSK", 0),
        )
        profile.cipher = getattr(
            scanned_profile,
            "cipher",
            getattr(api.const, "CIPHER_TYPE_CCMP", 0),
        )
    else:
        profile.ssid = ssid
        profile.auth = getattr(api.const, "AUTH_ALG_OPEN", 0)
        profile.akm = resolve_akm_value(api, security)
        profile.cipher = getattr(api.const, "CIPHER_TYPE_CCMP", 0)
    profile.key = password
    return profile


def connect_once(
    api: WiFiApi,
    iface: Any,
    ssid: str,
    password: str,
    security: str,
    connect_time: float,
    scanned_profile: Any | None = None,
) -> bool:
    """使用单个候选密码尝试连接目标 WiFi。

    参数：
        api: 平台无线后端 API。
        iface: 无线网卡对象。
        ssid: 目标 WiFi 名称。
        password: 待测试密码。
        security: 安全类型。
        connect_time: 连接等待秒数。
        scanned_profile: 扫描阶段获取的网络配置对象。
    返回：
        连接成功返回 True，否则返回 False。
    """
    if api.system == "Darwin":
        connected = iface.connect(ssid, password)
        time.sleep(connect_time)
        if connected and iface.status() == api.const.IFACE_CONNECTED:
            try:
                iface.disconnect()
            except Exception:
                pass
            return True
        return False

    profile = build_profile(api, ssid, password, security, scanned_profile)
    added_profile = None
    try:
        try:
            iface.remove_network_profile(profile)
        except Exception:
            pass
        added_profile = iface.add_network_profile(profile)
        iface.connect(added_profile)
        time.sleep(connect_time)
        connected = iface.status() == api.const.IFACE_CONNECTED
        if connected:
            try:
                iface.disconnect()
            except Exception:
                pass
        return connected
    finally:
        if added_profile is not None:
            try:
                iface.remove_network_profile(profile)
            except Exception:
                pass


__all__ = [
    "WiFiApi",
    "build_profile",
    "clean_one_line",
    "connect_once",
    "get_interfaces",
    "load_wifi_api",
    "network_bssid",
    "network_security",
    "network_ssid",
    "resolve_akm_value",
    "scan_networks",
    "select_interface",
]
