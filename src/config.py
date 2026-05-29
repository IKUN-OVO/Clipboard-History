"""配置管理模块 - 读写 %APPDATA%/ClipboardHistory/config.json"""

import json
import os
from dataclasses import dataclass, field


APP_NAME = "ClipboardHistory"
APP_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), APP_NAME)
DB_PATH = os.path.join(APP_DIR, "clipboard.db")
CONFIG_PATH = os.path.join(APP_DIR, "config.json")


@dataclass
class AppConfig:
    retention_days: int = 3          # 保留天数: 1, 3, 5
    max_image_mb: int = 10           # 图片最大存储 MB
    auto_start: bool = False         # 开机自启

    @staticmethod
    def load() -> "AppConfig":
        os.makedirs(APP_DIR, exist_ok=True)
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return AppConfig(
                    retention_days=data.get("retention_days", 3),
                    max_image_mb=data.get("max_image_mb", 10),
                    auto_start=data.get("auto_start", False),
                )
            except (json.JSONDecodeError, KeyError):
                pass
        cfg = AppConfig()
        cfg.save()
        return cfg

    def save(self):
        os.makedirs(APP_DIR, exist_ok=True)
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump({
                "retention_days": self.retention_days,
                "max_image_mb": self.max_image_mb,
                "auto_start": self.auto_start,
            }, f, indent=2)
