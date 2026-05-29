# 技术规范文档

## 技术栈

| 层 | 技术 | 说明 |
|----|------|------|
| UI 框架 | PySide6 ≥ 6.6.0 | Qt for Python，内置 QClipboard、QSystemTrayIcon |
| 数据存储 | SQLite3 (标准库) | 零依赖，FTS5 全文搜索 |
| 图像处理 | Pillow ≥ 10.0  + QImage/QPixmap | 缩略图生成、格式转换 |
| 系统 API | ctypes + Win32 API | 全局热键 (RegisterHotKey)、剪贴板序列号 |
| 打包 | PyInstaller ≥ 6.0 | --onefile 单 exe 输出 |
| 语言 | Python 3.11+ | |

## 核心模块

| 模块 | 文件 | 职责 |
|------|------|------|
| 配置管理 | src/config.py | 读写配置，管理 AppData 路径 |
| 数据库 | src/data_manager.py | SQLite CRUD、FTS5 搜索、过期清理 |
| 剪贴板监控 | src/clipboard_monitor.py | 轮询剪贴板序列号，捕获文本/图片 |
| 导出 | src/export_manager.py | TXT / HTML 格式导出 |
| 全局热键 | src/hotkey_manager.py | Win32 RegisterHotKey + NativeEventFilter |
| 系统托盘 | src/ui/tray_manager.py | QSystemTrayIcon + 右键菜单 |
| 主窗口 | src/ui/main_window.py | 搜索栏 + 卡片列表 + 状态栏 |
| 卡片组件 | src/ui/card_widget.py | 单条记录展示 + 操作按钮 |
| 设置对话框 | src/ui/settings_dialog.py | 保留天数、图片限制等设置 |
| 样式 | src/ui/styles.py | QSS 全局样式表 |
| 工具函数 | src/utils.py | MD5、文本截断、时间格式化 |
| 应用入口 | src/app.py | 各模块初始化和生命周期管理 |
| 启动 | main.py | 程序入口点 |

## 关键数据流

```
Windows 剪贴板 ──[序列号变化]──> ClipboardMonitor ──[content_captured 信号]──> MainWindow
                                                                              │
                                                                     ┌─────────┼─────────┐
                                                                     ▼         ▼         ▼
                                                              DataManager  CardWidget  ExportManager
                                                                   │
                                                              SQLite DB
```

## 去重策略

两层防护：
1. **自有写入标记**: 程序写回剪贴板前设置标志，下次轮询跳过
2. **MD5 + 时间窗口**: 5秒内相同内容的 MD5 视为重复，刷新原记录时间而非新增

## 图片处理策略

- 原始图片 ≤ 10MB: 完整存储为 PNG BLOB
- 原始图片 > 10MB: 仅存储缩略图 + 元数据
- 缩略图: 最大宽 200px，保持比例，Lanczos 滤波
