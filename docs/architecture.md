# 系统架构文档

## 核心类图

```
┌─────────────┐     ┌──────────────────┐     ┌──────────────┐
│   main.py   │────>│     app.py       │────>│ clipboard    │
│   (入口)     │     │  (初始化编排)     │     │ _monitor.py  │
└─────────────┘     └──────────────────┘     └──────────────┘
                           │                        │
                           │              ┌─────────┴──────────┐
                           ▼              ▼                    ▼
                    ┌──────────────┐ ┌──────────┐     ┌──────────────┐
                    │ data_manager │ │ tray_    │     │ hotkey_      │
                    │ .py          │ │ manager  │     │ manager.py   │
                    └──────────────┘ └──────────┘     └──────────────┘
                           │              │                    │
                           ▼              ▼                    ▼
                    ┌──────────────┐ ┌──────────────────────────────┐
                    │  SQLite DB   │ │        main_window.py        │
                    └──────────────┘ │  ┌────────────────────────┐  │
                                     │  │    card_widget.py      │  │
                                     │  │  (N 个实例，分批加载)    │  │
                                     │  └────────────────────────┘  │
                                     │  ┌────────────────────────┐  │
                                     │  │   settings_dialog.py   │  │
                                     │  └────────────────────────┘  │
                                     │  ┌────────────────────────┐  │
                                     │  │   export_manager.py    │  │
                                     │  └────────────────────────┘  │
                                     └──────────────────────────────┘
```

## 模块依赖关系

```
config.py        ← 无依赖，最底层
utils.py         ← 无依赖
data_manager.py  ← config.py
export_manager.py ← data_manager.py
styles.py        ← 无依赖
card_widget.py   ← utils.py
hotkey_manager.py ← 无依赖（仅 ctypes）
tray_manager.py  ← 无依赖（纯 QSystemTrayIcon）
main_window.py   ← data_manager, card_widget, styles
settings_dialog.py ← config
app.py           ← 所有模块（顶层组装）
```

## 数据库表结构

```sql
CREATE TABLE clipboard_entries (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    content_type    TEXT NOT NULL CHECK(content_type IN ('text', 'image')),
    content_text    TEXT,
    content_image   BLOB,
    image_size      TEXT,
    preview_text    TEXT NOT NULL,
    thumbnail       BLOB,
    is_pinned       INTEGER NOT NULL DEFAULT 0,
    created_at      TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
    expires_at      TEXT NOT NULL
);

CREATE VIRTUAL TABLE entries_fts USING fts5(
    content_text, preview_text,
    content='clipboard_entries', content_rowid='id',
    tokenize='unicode61'
);
```

## 应用生命周期

```
启动:
  main.py → QApplication()
         → DataManager(DB_PATH)
         → Config.load()
         → ClipboardMonitor.start()
         → TrayManager 创建托盘
         → HotkeyManager.register()
         → MainWindow 创建(隐藏)
         → app.exec()

关闭 (托盘→退出):
         → HotkeyManager.unregister()
         → ClipboardMonitor.stop()
         → DataManager.cleanup_expired()
         → DataManager.close()
         → QApplication.quit()
```

## 剪贴板监控流程

```
QTimer (500ms) ──> GetClipboardSequenceNumber()
                   │
                   ├── 序列号未变化 ──> return (跳过)
                   │
                   └── 序列号变化 ──> 检查 self_write_pending?
                                      │
                                      ├── True ──> 重置标记, return
                                      │
                                      └── False ──> clipboard().mimeData()
                                                     │
                                                     ├── hasImage() ──> 生成缩略图, MD5去重
                                                     └── hasText()  ──> 截取预览, MD5去重
                                                                       │
                                                                       └── content_captured 信号
```
