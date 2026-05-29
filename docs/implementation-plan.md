# 项目实施计划

## 总体阶段划分

| 阶段 | 名称 | 预计 | 内容 |
|------|------|------|------|
| 一 | 基础设施 | - | 目录、配置、工具函数、数据库层 |
| 二 | 核心功能 | - | 剪贴板监控 |
| 三 | UI 构建 | - | 卡片、主窗口、托盘、热键 |
| 四 | 辅助功能 | - | 设置、导出 |
| 五 | 打磨打包 | - | 错误处理、样式微调、打包exe |

---

## 阶段一：基础设施

### 已完成
- [x] 项目目录结构
- [x] requirements.txt
- [x] src/config.py - 配置管理
- [x] src/utils.py - 工具函数

### 待完成
- [ ] **Step 1.3**: 实现 data_manager.py
  - _init_schema() 建表 + FTS5
  - CRUD 方法
  - cleanup_expired()
  - 分批查询 get_entries()
  - **验证**: 运行独立测试脚本，插入/查询/删除/搜索/清理

### 验证点
```bash
python -c "from src.data_manager import DataManager; ..."
```

---

## 阶段二：核心功能

- [ ] **Step 2.1**: 实现 clipboard_monitor.py
  - QTimer 轮询序列号
  - 文本/图片捕获
  - MD5 去重 + 自有写入保护
  - **验证**: 启动监控器，复制文本和图片，观察 content_captured 信号输出

---

## 阶段三：UI 构建

- [ ] **Step 3.1**: 实现 styles.py - QSS 样式表
- [ ] **Step 3.2**: 实现 card_widget.py - 单条卡片组件
- [ ] **Step 3.3**: 实现 main_window.py - 主窗口
- [ ] **Step 3.4**: 实现 tray_manager.py - 系统托盘
- [ ] **Step 3.5**: 实现 hotkey_manager.py - 全局热键
- [ ] **Step 3.6**: 实现 app.py - 组装入口 + main.py
- [ ] **验证**: 完整运行，复制内容 → 托盘 → 热键呼出窗口 → 卡片操作

---

## 阶段四：辅助功能

- [ ] **Step 4.1**: 实现 settings_dialog.py
- [ ] **Step 4.2**: 实现 export_manager.py
- [ ] **验证**: 修改保留天数 → 验证 expires_at 变化；导出 .txt / .html 文件

---

## 阶段五：打磨与打包

- [ ] **Step 5.1**: 边界情况处理（空数据、图片过大、热键冲突等）
- [ ] **Step 5.2**: 准备图标资源 (icon.ico)
- [ ] **Step 5.3**: PyInstaller 打包为单 .exe
- [ ] **Step 5.4**: 最终验收测试

---

## 当前进度

**当前阶段**: 阶段一
**下一步**: 实现 data_manager.py
