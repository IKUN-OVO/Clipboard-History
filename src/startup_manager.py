"""Windows 开机自启管理 - 通过 Startup 文件夹快捷方式"""

import os
import sys


def _get_startup_dir() -> str:
    """获取 Windows Startup 文件夹路径"""
    return os.path.join(
        os.environ.get("APPDATA", os.path.expanduser("~")),
        "Microsoft", "Windows", "Start Menu", "Programs", "Startup",
    )


def _get_bat_path() -> str:
    return os.path.join(_get_startup_dir(), "ClipboardHistory.bat")


def enable_auto_start():
    """创建开机启动脚本"""
    startup_dir = _get_startup_dir()
    os.makedirs(startup_dir, exist_ok=True)

    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    pythonw = sys.executable.replace("python.exe", "pythonw.exe")

    bat_content = f'@echo off\ncd /d "{project_dir}"\nstart "" "{pythonw}" "{project_dir}\\main.py"\n'

    with open(_get_bat_path(), "w", encoding="utf-8") as f:
        f.write(bat_content)


def disable_auto_start():
    """删除开机启动脚本"""
    bat_path = _get_bat_path()
    if os.path.exists(bat_path):
        os.remove(bat_path)


def is_auto_start_enabled() -> bool:
    return os.path.exists(_get_bat_path())
