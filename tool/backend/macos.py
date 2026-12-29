# -*- coding: utf-8 -*-
"""
文件说明：macOS WiFi 后端实现。
核心功能：在 macOS 上提供与 pywifi 兼容的扫描、状态查询与连接接口。
支持 macOS 14+ (airport 已废弃) 与 macOS 15+ (airport 已移除)，
优先使用 CoreWLAN 框架扫描，system_profiler 作为备用方案。
创建人：白恒aead
"""
from __future__ import annotations

import logging
import subprocess
import time
from dataclasses import dataclass
from enum import IntEnum

logger = logging.getLogger(__name__)

try:
    from CoreWLAN import CWWiFiClient

    HAS_COREWLAN = True
except ImportError:
    HAS_COREWLAN = False

DEFAULT_INTERFACE = "en0"
DEFAULT_RSSI = -100


class MacOSWiFiStatus(IntEnum):
    """WiFi 连接状态。"""

    DISCONNECTED = 0
    SCANNING = 1
    CONNECTING = 2
    CONNECTED = 3
    INACTIVE = 4


@dataclass
class WiFiNetwork:
    """WiFi 网络信息，兼容 pywifi 的扫描结果。

    属性：
        ssid: WiFi 名称。
        bssid: 接入点 MAC 地址。
        rssi: 信号强度 (dBm)。
        channel: 信道。
        security: 安全类型描述。
        auth: 认证算法值，用于兼容 pywifi。
        akm: 密钥管理算法列表，用于兼容 pywifi。
        cipher: 加密单元值，用于兼容 pywifi。
    """

    ssid: str
    bssid: str
    rssi: int
    channel: int
    security: str
    auth: int = 0
    akm: list[int] | None = None
    cipher: int = 0

    def __post_init__(self) -> None:
        if self.akm is None:
            if "WPA3" in self.security:
                self.akm = [6]
            elif "WPA2" in self.security:
                self.akm = [4]
            elif "WPA" in self.security:
                self.akm = [2]
            else:
                self.akm = [0]


def _run_command(command: list[str], timeout: float) -> subprocess.CompletedProcess[str] | None:
    """执行系统命令，统一处理超时与执行异常。

    参数：
        command: 完整命令参数列表。
        timeout: 超时秒数。
    返回：
        成功启动进程时返回执行结果，异常时返回 None。
    """
    try:
        return subprocess.run(command, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        logger.warning("命令执行超时：%s", " ".join(command))
    except OSError as exc:
        logger.warning("命令执行失败：%s，原因：%s", " ".join(command), exc)
    return None


def parse_system_profiler_output(output: str) -> list[WiFiNetwork]:
    """解析 system_profiler SPAirPortDataType 文本输出。

    参数：
        output: system_profiler 的标准输出文本。
    返回：
        解析得到的 WiFi 网络列表。
    """
    networks: list[WiFiNetwork] = []
    in_network_section = False
    section_indent = -1
    ssid_indent = -1
    network_data: dict[str, str | int] = {}

    def save_network() -> None:
        if network_data and network_data.get("ssid"):
            networks.append(
                WiFiNetwork(
                    ssid=str(network_data["ssid"]),
                    bssid=str(network_data.get("bssid", "")),
                    rssi=int(network_data.get("rssi", DEFAULT_RSSI)),
                    channel=int(network_data.get("channel", 0)),
                    security=str(network_data.get("security", "Unknown")),
                )
            )

    for line in output.split("\n"):
        if not line.strip():
            continue

        indent = len(line) - len(line.lstrip())

        if "Current Network Information:" in line or "Other Local Wi-Fi Networks:" in line:
            save_network()
            network_data = {}
            in_network_section = True
            section_indent = indent
            ssid_indent = -1
            continue

        if not in_network_section:
            continue

        if indent <= section_indent:
            save_network()
            network_data = {}
            in_network_section = False
            section_indent = -1
            ssid_indent = -1
            continue

        stripped = line.strip()
        if ssid_indent == -1 and stripped.endswith(":"):
            ssid_indent = indent

        if indent == ssid_indent and stripped.endswith(":"):
            save_network()
            network_data = {"ssid": stripped[:-1]}
        elif ssid_indent != -1 and indent > ssid_indent:
            _parse_network_field(stripped, network_data)

    save_network()
    return networks


def _parse_network_field(line: str, data: dict[str, str | int]) -> None:
    """解析单个网络属性行并写入字典。

    参数：
        line: 去除缩进后的属性行。
        data: 当前网络数据字典。
    """
    if "Security:" in line:
        data["security"] = line.split("Security:")[-1].strip()
    elif "Signal / Noise:" in line:
        try:
            signal_part = line.split("Signal / Noise:")[-1].strip()
            rssi_str = signal_part.split("/")[0].strip().replace("dBm", "").strip()
            data["rssi"] = int(rssi_str)
        except (ValueError, IndexError):
            data["rssi"] = DEFAULT_RSSI
    elif "Channel:" in line:
        try:
            channel_part = line.split("Channel:")[-1].strip()
            data["channel"] = int(channel_part.split()[0])
        except (ValueError, IndexError):
            data["channel"] = 0


class MacOSWiFiInterface:
    """macOS WiFi 接口类，模拟 pywifi 的 Interface。"""

    AIRPORT_PATH = (
        "/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current"
        "/Resources/airport"
    )

    def __init__(self, interface_name: str = DEFAULT_INTERFACE) -> None:
        self.interface_name = interface_name
        self._status = MacOSWiFiStatus.DISCONNECTED
        self._scan_results: list[WiFiNetwork] = []

    def name(self) -> str:
        """返回接口名称。"""
        return self.interface_name

    def status(self) -> MacOSWiFiStatus:
        """获取当前连接状态。"""
        result = _run_command(
            ["networksetup", "-getairportnetwork", self.interface_name],
            timeout=10,
        )
        if result is None:
            return MacOSWiFiStatus.INACTIVE
        output = result.stdout + result.stderr
        if "You are not associated" in output or "is not associated" in output:
            return MacOSWiFiStatus.DISCONNECTED
        if "Current Wi-Fi Network" in output:
            return MacOSWiFiStatus.CONNECTED
        if result.returncode == 0 and result.stdout.strip() and "Wi-Fi" not in result.stdout:
            return MacOSWiFiStatus.CONNECTED
        return MacOSWiFiStatus.INACTIVE

    def scan(self) -> None:
        """开始扫描 WiFi，使用 CoreWLAN 触发主动扫描。"""
        self._status = MacOSWiFiStatus.SCANNING
        if not HAS_COREWLAN:
            return
        try:
            client = CWWiFiClient.sharedWiFiClient()
            iface = client.interface()
            if iface:
                iface.scanForNetworksWithName_error_(None, None)
        except Exception as exc:
            logger.debug("CoreWLAN 触发扫描失败：%s", exc)

    def _scan_with_corewlan(self) -> list[WiFiNetwork] | None:
        """使用 CoreWLAN 框架扫描 WiFi。

        返回：
            扫描成功返回网络列表；不可用或未授权定位服务时返回 None 以走回退方案。
        """
        if not HAS_COREWLAN:
            return None
        try:
            client = CWWiFiClient.sharedWiFiClient()
            iface = client.interface()
            if not iface:
                return None

            scan_results, _ = iface.scanForNetworksWithName_error_(None, None)
            if not scan_results:
                return None

            first = list(scan_results)[0]
            if first.ssid() is None:
                return None

            networks = []
            for network in scan_results:
                ssid = network.ssid() or ""
                bssid = network.bssid() or ""
                rssi = network.rssiValue()
                channel_obj = network.wlanChannel()
                channel = channel_obj.channelNumber() if channel_obj else 0
                sec_mode = network.securityMode() if hasattr(network, "securityMode") else -1
                networks.append(
                    WiFiNetwork(
                        ssid=ssid,
                        bssid=bssid,
                        rssi=rssi,
                        channel=channel,
                        security=self._corewlan_security_str(sec_mode),
                    )
                )
            return networks
        except Exception as exc:
            logger.debug("CoreWLAN 扫描失败：%s", exc)
            return None

    @staticmethod
    def _corewlan_security_str(mode: int) -> str:
        """将 CoreWLAN securityMode 枚举转为可读字符串。"""
        mapping = {
            0: "None",
            1: "WEP",
            2: "WPA Personal",
            3: "WPA2 Personal",
            4: "WPA Enterprise",
            5: "WPA2 Enterprise",
            6: "WPA3 Personal",
            7: "WPA3 Enterprise",
            8: "WPA3 Transition",
        }
        return mapping.get(mode, "Unknown")

    def _scan_with_system_profiler(self) -> list[WiFiNetwork]:
        """使用 system_profiler SPAirPortDataType 解析 WiFi 列表。"""
        result = _run_command(["system_profiler", "SPAirPortDataType"], timeout=30)
        if result is None or result.returncode != 0:
            return []
        return parse_system_profiler_output(result.stdout)

    def scan_results(self) -> list[WiFiNetwork]:
        """获取扫描结果，优先 CoreWLAN，失败时回退 system_profiler。"""
        networks = self._scan_with_corewlan()
        if networks is None:
            networks = self._scan_with_system_profiler()
        self._scan_results = networks
        self._status = MacOSWiFiStatus.DISCONNECTED
        return networks

    def disconnect(self) -> bool:
        """断开当前 WiFi 连接。"""
        off_result = _run_command(
            ["networksetup", "-setairportpower", self.interface_name, "off"],
            timeout=10,
        )
        time.sleep(1)
        on_result = _run_command(
            ["networksetup", "-setairportpower", self.interface_name, "on"],
            timeout=10,
        )
        return bool(off_result and on_result and on_result.returncode == 0)

    def connect(self, ssid: str, password: str, security: str = "WPA2") -> bool:
        """使用 networksetup 连接到指定 WiFi 网络。

        参数：
            ssid: WiFi 名称。
            password: WiFi 密码。
            security: 安全类型描述，保留参数以兼容调用方。
        返回：
            连接成功返回 True，否则返回 False。
        """
        self._status = MacOSWiFiStatus.CONNECTING
        result = _run_command(
            ["networksetup", "-setairportnetwork", self.interface_name, ssid, password],
            timeout=30,
        )
        if result is not None and result.returncode == 0 and "Error" not in result.stderr:
            time.sleep(2)
            if self.status() == MacOSWiFiStatus.CONNECTED:
                self._status = MacOSWiFiStatus.CONNECTED
                return True

        self._status = MacOSWiFiStatus.DISCONNECTED
        return False

    def get_current_network(self) -> str | None:
        """获取当前连接的 WiFi 名称。"""
        result = _run_command(
            ["networksetup", "-getairportnetwork", self.interface_name],
            timeout=10,
        )
        if result is not None and "Current Wi-Fi Network:" in result.stdout:
            return result.stdout.split(":")[-1].strip()
        return None

    def remove_network_profile(self, profile: object) -> None:
        """移除网络配置（pywifi 兼容空操作）。"""
        return None

    def add_network_profile(self, profile: "MacOSProfile") -> "MacOSProfile":
        """添加网络配置（pywifi 兼容方法），直接返回传入的配置对象。"""
        return profile

    def connect_with_profile(self, profile: "MacOSProfile") -> bool:
        """使用 profile 对象连接 WiFi（pywifi 兼容方法）。"""
        return self.connect(profile.ssid, profile.key)


class MacOSWiFi:
    """macOS WiFi 管理类，模拟 pywifi 的 PyWiFi。"""

    def __init__(self) -> None:
        self._interfaces: list[MacOSWiFiInterface] = []
        self._detect_interfaces()

    def _detect_interfaces(self) -> None:
        """检测可用的 WiFi 接口。"""
        result = _run_command(["networksetup", "-listallhardwareports"], timeout=10)
        if result is not None:
            lines = result.stdout.split("\n")
            for index, line in enumerate(lines):
                if "Wi-Fi" not in line and "AirPort" not in line:
                    continue
                if index + 1 < len(lines) and "Device:" in lines[index + 1]:
                    device = lines[index + 1].split(":")[-1].strip()
                    self._interfaces.append(MacOSWiFiInterface(device))

        if not self._interfaces:
            self._interfaces.append(MacOSWiFiInterface(DEFAULT_INTERFACE))

    def interfaces(self) -> list[MacOSWiFiInterface]:
        """返回所有 WiFi 接口。"""
        return self._interfaces


class MacOSConst:
    """状态与算法常量，与 pywifi.const 兼容。"""

    IFACE_DISCONNECTED = MacOSWiFiStatus.DISCONNECTED
    IFACE_SCANNING = MacOSWiFiStatus.SCANNING
    IFACE_CONNECTING = MacOSWiFiStatus.CONNECTING
    IFACE_CONNECTED = MacOSWiFiStatus.CONNECTED
    IFACE_INACTIVE = MacOSWiFiStatus.INACTIVE

    AKM_TYPE_NONE = 0
    AKM_TYPE_WPA = 1
    AKM_TYPE_WPAPSK = 2
    AKM_TYPE_WPA2 = 3
    AKM_TYPE_WPA2PSK = 4
    AKM_TYPE_WPA3 = 5
    AKM_TYPE_WPA3SAE = 6

    AUTH_ALG_OPEN = 0
    CIPHER_TYPE_CCMP = 0


class MacOSProfile:
    """兼容 pywifi 的 Profile 类。"""

    def __init__(self) -> None:
        self.ssid = ""
        self.auth = MacOSConst.AUTH_ALG_OPEN
        self.akm = [MacOSConst.AKM_TYPE_WPA2PSK]
        self.cipher = MacOSConst.CIPHER_TYPE_CCMP
        self.key = ""


__all__ = [
    "DEFAULT_INTERFACE",
    "HAS_COREWLAN",
    "MacOSConst",
    "MacOSProfile",
    "MacOSWiFi",
    "MacOSWiFiInterface",
    "MacOSWiFiStatus",
    "WiFiNetwork",
    "parse_system_profiler_output",
]
