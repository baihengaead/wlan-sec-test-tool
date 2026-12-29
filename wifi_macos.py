# -*- coding: UTF-8 -*-
"""
文件说明：macOS WiFi 后端兼容薄入口。
核心功能：重导出 wlan_sec_test_tool.backend.macos 的公开接口，兼容旧导入路径。
创建人：白恒aead
"""
from __future__ import annotations

from wlan_sec_test_tool.backend.macos import (
    HAS_COREWLAN,
    MacOSConst,
    MacOSProfile,
    MacOSWiFi,
    MacOSWiFiInterface,
    MacOSWiFiStatus,
    WiFiNetwork,
    parse_system_profiler_output,
)

__all__ = [
    "HAS_COREWLAN",
    "MacOSConst",
    "MacOSProfile",
    "MacOSWiFi",
    "MacOSWiFiInterface",
    "MacOSWiFiStatus",
    "WiFiNetwork",
    "parse_system_profiler_output",
]


def _self_test() -> None:
    """执行基础自检并打印网卡与扫描结果。"""
    print("=== macOS WiFi 工具测试 ===")
    interfaces = MacOSWiFi().interfaces()
    print(f"\n找到 {len(interfaces)} 个 WiFi 接口:")
    for iface in interfaces:
        print(f"  - {iface.name()}")
        print(f"    状态: {iface.status()}")
        current = iface.get_current_network()
        if current:
            print(f"    当前连接: {current}")

    if not interfaces:
        return

    print("\n正在扫描 WiFi...")
    iface = interfaces[0]
    iface.scan()
    import time

    time.sleep(3)
    results = iface.scan_results()
    print(f"\n找到 {len(results)} 个 WiFi 网络:")
    for network in results[:10]:
        print(f"  - {network.ssid}")
        print(f"    信号: {network.rssi} dBm, 频道: {network.channel}, 安全: {network.security}")


if __name__ == "__main__":
    _self_test()
