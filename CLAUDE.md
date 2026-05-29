# ClipboardHistory - Windows剪贴板历史记录工具

## 项目简介

Windows 桌面应用，自动记录剪贴板文字和图片，支持搜索、管理和回贴。

**技术栈**: Python 3.11+ / PySide6 / SQLite3

## 标准文档索引

开发前先阅读以下文档，确保理解项目全貌：

| 文档 | 路径 | 说明 |
|------|------|------|
| 产品需求 | [docs/requirements.md](docs/requirements.md) | 功能需求和验收标准 |
| 技术规范 | [docs/tech-spec.md](docs/tech-spec.md) | 技术栈、模块列表、关键决策 |
| UI设计规范 | [docs/design-spec.md](docs/design-spec.md) | 色彩、尺寸、布局、动效 |
| 系统架构 | [docs/architecture.md](docs/architecture.md) | 类图、模块依赖、生命周期 |
| 实施计划 | [docs/implementation-plan.md](docs/implementation-plan.md) | 分阶段步骤和当前进度 |

## 开发日志

每日开发日志存放在 [dev-logs/](dev-logs/) 目录，按日期命名。

模板: [dev-logs/TEMPLATE.md](dev-logs/TEMPLATE.md)

每次开始开发时，先创建当天的日志文件，结束开发时更新日志。

## 目录结构

```
agent/
├── CLAUDE.md                 # 本文件 - 项目指引
├── requirements.txt          # pip 依赖
├── main.py                   # 程序入口 (待创建)
├── src/                      # 源代码
│   ├── app.py                # 应用初始化编排 (待创建)
│   ├── config.py             # 配置管理 ✓
│   ├── utils.py              # 工具函数 ✓
│   ├── data_manager.py       # SQLite 数据层 (待创建)
│   ├── clipboard_monitor.py  # 剪贴板监控 (待创建)
│   ├── hotkey_manager.py     # 全局热键 (待创建)
│   ├── export_manager.py     # 导出功能 (待创建)
│   └── ui/                   # UI 模块
│       ├── main_window.py    # 主窗口 (待创建)
│       ├── card_widget.py    # 卡片组件 (待创建)
│       ├── tray_manager.py   # 系统托盘 (待创建)
│       ├── settings_dialog.py # 设置对话框 (待创建)
│       └── styles.py         # QSS 样式 (待创建)
├── docs/                     # 标准文档
├── dev-logs/                 # 开发日志
└── resources/                # 图标等资源 (待创建)
```

## 开发工作流

1. **开始开发**: 检查 [docs/implementation-plan.md](docs/implementation-plan.md) 了解当前进度
2. **查阅规范**: 根据当前任务查看对应的标准文档
3. **创建日志**: 在 `dev-logs/` 下创建当日日志文件
4. **分步推进**: 每个模块完成后独立验证，再进入下一步
5. **更新日志**: 开发结束后更新日志的完成事项和待办

## 编码规范

- 使用中文注释和UI文案
- 类名 PascalCase，函数名 snake_case，常量 UPPER_SNAKE
- 信号按 Qt 惯例命名: `content_captured`, `copy_requested` 等
- 每行不超过 100 字符
- 数据访问全部通过 DataManager，UI 层不直接操作 SQL
- 不引入未在 requirements.txt 中的依赖
