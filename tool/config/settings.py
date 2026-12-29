# -*- coding: utf-8 -*-
"""
文件说明：项目路径与设置持久化模块。
核心功能：统一管理 config、log、dict 目录路径，容错读取与保存 settings.json。
创建人：白恒aead
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from tool.core.errors import ConfigError
from tool.core.models import AppSettings


@dataclass(frozen=True)
class ProjectPaths:
    """项目运行期目录与文件路径集合。

    属性：
        root: 项目根目录，默认自动识别为包含 pyproject.toml 的项目根目录。
        config_dir: 配置目录。
        log_dir: 日志目录。
        dict_dir: 密码字典目录。
        config_file: 设置文件 config/settings.json。
        pwd_dict_file: 密码字典文件 dict/pwdict.json。
    """

    root: Path
    config_dir: Path
    log_dir: Path
    dict_dir: Path
    config_file: Path
    pwd_dict_file: Path

    @classmethod
    def from_root(cls, root: Path | str) -> "ProjectPaths":
        """基于指定根目录构建路径集合。

        参数：
            root: 项目根目录。
        返回：
            路径集合对象。
        """
        root_path = Path(root)
        config_dir = root_path / "config"
        log_dir = root_path / "log"
        dict_dir = root_path / "dict"
        return cls(
            root=root_path,
            config_dir=config_dir,
            log_dir=log_dir,
            dict_dir=dict_dir,
            config_file=config_dir / "settings.json",
            pwd_dict_file=dict_dir / "pwdict.json",
        )

    @classmethod
    def from_cwd(cls) -> "ProjectPaths":
        """基于当前工作目录构建路径集合。"""
        return cls.from_root(Path.cwd())

    @classmethod
    def discover(cls, start: Path | str | None = None) -> "ProjectPaths":
        """自动识别项目根目录并构建路径集合。

        优先使用当前工作目录（或指定目录）作为项目根；若当前目录不是项目根目录
        （例如 IDE 工作目录被设置为包目录），则回退到包含 pyproject.toml 的源码根目录，
        避免日志与配置被写入包目录内部。

        参数：
            start: 起始目录，默认取当前工作目录。
        返回：
            路径集合对象。
        """
        cwd = Path(start).resolve() if start is not None else Path.cwd().resolve()
        if cls._is_project_root(cwd):
            return cls.from_root(cwd)
        package_root = Path(__file__).resolve().parents[2]
        if cls._is_project_root(package_root):
            return cls.from_root(package_root)
        return cls.from_root(cwd)

    @staticmethod
    def _is_project_root(path: Path) -> bool:
        """判断目录是否为项目根目录。

        参数：
            path: 待判断目录。
        返回：
            同时存在 pyproject.toml 与 tool 包目录时返回 True。
        """
        return (path / "pyproject.toml").is_file() and (path / "tool").is_dir()

    def ensure_dirs(self) -> None:
        """确保 config、log、dict 目录存在。"""
        for directory in (self.config_dir, self.log_dir, self.dict_dir):
            directory.mkdir(parents=True, exist_ok=True)

    def resolve_password_file(self, raw_path: str) -> Path:
        """将设置中的密码本路径解析为绝对路径。

        参数：
            raw_path: 设置中保存的路径，可能为相对路径。
        返回：
            解析后的绝对路径。
        """
        candidate = Path(raw_path)
        if candidate.is_absolute():
            return candidate
        return self.root / candidate


class SettingsStore:
    """settings.json 读写器，读取失败时自动回退默认设置。

    属性：
        config_file: 设置文件路径。
    """

    def __init__(
        self,
        config_file: Path,
        on_warning: Callable[[str], None] | None = None,
    ) -> None:
        self.config_file = Path(config_file)
        self._on_warning = on_warning

    def load(self) -> AppSettings:
        """读取设置，文件缺失时写入默认设置，文件损坏时回退默认值。

        返回：
            归一化后的设置对象。
        """
        if not self.config_file.exists():
            settings = AppSettings()
            try:
                self.save(settings)
            except ConfigError as exc:
                self._warn(f"初始化配置文件失败，将使用内存默认设置：{exc}")
            return settings

        try:
            with self.config_file.open("r", encoding="utf-8") as file:
                raw_data = json.load(file)
        except (OSError, json.JSONDecodeError) as exc:
            self._warn(f"配置文件读取失败，已回退默认设置：{exc}")
            return AppSettings()

        if not isinstance(raw_data, dict):
            self._warn("配置文件格式无效，已回退默认设置。")
            return AppSettings()
        return AppSettings.from_dict(raw_data)

    def save(self, settings: AppSettings) -> None:
        """将设置写入配置文件。

        参数：
            settings: 待保存的设置对象。
        异常：
            ConfigError: 写入失败时抛出。
        """
        try:
            self.config_file.parent.mkdir(parents=True, exist_ok=True)
            with self.config_file.open("w", encoding="utf-8") as file:
                json.dump(settings.to_dict(), file, indent=4)
        except OSError as exc:
            raise ConfigError(f"保存配置文件失败：{self.config_file}，{exc}") from exc

    def _warn(self, message: str) -> None:
        """调用外部告警回调。

        参数：
            message: 告警文本。
        """
        if self._on_warning is not None:
            self._on_warning(message)


__all__ = ["ProjectPaths", "SettingsStore"]
