"""应用初始化编排 - 组装所有模块并管理生命周期"""

import sys
import os
from PySide6.QtWidgets import QApplication, QMessageBox
from PySide6.QtCore import Qt

from src.config import AppConfig, APP_DIR
from src.data_manager import DataManager
from src.clipboard_monitor import ClipboardMonitor
from src.hotkey_manager import HotkeyManager
from src.ui.main_window import MainWindow
from src.ui.tray_manager import TrayManager
from src.startup_manager import enable_auto_start, disable_auto_start

PID_FILE = os.path.join(APP_DIR, "app.pid")

# 全局引用
_app: QApplication | None = None
_config: AppConfig | None = None
_data_manager: DataManager | None = None
_monitor: ClipboardMonitor | None = None
_tray: TrayManager | None = None
_hotkey: HotkeyManager | None = None
_main_window: MainWindow | None = None


def get_data_manager() -> DataManager | None:
    return _data_manager


def get_clipboard_monitor() -> ClipboardMonitor | None:
    return _monitor


def _is_process_running(pid: int) -> bool:
    """检查指定 PID 的进程是否仍在运行"""
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(0x0400, False, pid)  # PROCESS_QUERY_INFORMATION
        if not handle:
            return False
        kernel32.CloseHandle(handle)
        return True
    except Exception:
        return False


def _check_single_instance() -> bool:
    """单实例检测。返回 True 表示可以继续运行。"""
    if os.path.exists(PID_FILE):
        try:
            with open(PID_FILE, "r") as f:
                old_pid = int(f.read().strip())
            if _is_process_running(old_pid):
                return False
        except (ValueError, FileNotFoundError):
            pass
    try:
        with open(PID_FILE, "w") as f:
            f.write(str(os.getpid()))
        return True
    except Exception:
        return True  # 写不了 PID 文件也不阻止启动


def get_main_window():
    return _main_window


def shutdown_app():
    global _hotkey, _monitor, _data_manager, _tray, _main_window
    if _main_window:
        _main_window._is_shutting_down = True
    if _tray:
        _tray.hide()
    if _hotkey:
        _hotkey.unregister()
    if _monitor:
        _monitor.stop()
    if _data_manager:
        _data_manager.cleanup_expired()
        _data_manager.close()
    try:
        if os.path.exists(PID_FILE):
            os.remove(PID_FILE)
    except Exception:
        pass
    if _app:
        _app.quit()


def init_app() -> int:
    global _app, _data_manager, _monitor, _tray, _hotkey, _main_window

    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    _app = QApplication(sys.argv)
    _app.setQuitOnLastWindowClosed(False)

    if not _check_single_instance():
        QMessageBox.information(None, "剪贴板历史", "程序已在运行中。")
        return 0

    config = AppConfig.load()
    _config = config

    if config.auto_start:
        enable_auto_start()
    else:
        disable_auto_start()

    _data_manager = DataManager()
    _data_manager.cleanup_expired()

    _monitor = ClipboardMonitor(_app, max_image_mb=config.max_image_mb)
    _monitor.start()

    _main_window = MainWindow(_data_manager)

    _tray = TrayManager(_app)
    _tray.set_main_window(_main_window)
    _tray.show()

    _hotkey = HotkeyManager()
    hwnd = int(_main_window.winId())
    _hotkey.register(hwnd)
    _hotkey.install_filter(_app)
    _hotkey.hotkey_activated.connect(_main_window.show_window)

    _monitor.content_captured.connect(_on_content_captured)

    return _app.exec()


def _on_content_captured(data: dict):
    """剪贴板监控器捕获到新内容"""
    global _data_manager, _main_window, _config
    if _data_manager is None:
        return

    retention_days = _config.retention_days if _config else 3

    entry_id = _data_manager.add_entry(
        content_type=data["type"],
        content_text=data.get("content_text"),
        content_image=data.get("content_image"),
        preview_text=data["preview_text"],
        thumbnail=data.get("thumbnail"),
        image_size=data.get("image_size"),
        retention_days=retention_days,
    )

    if entry_id is None:
        return  # 去重跳过

    data["id"] = entry_id
    data["created_at"] = _data_manager.get_entry_by_id(entry_id)["created_at"]

    # 分批清理 (每50条)
    if entry_id % 50 == 0:
        _data_manager.cleanup_expired()

    if _main_window:
        _main_window.add_new_entry(data)
