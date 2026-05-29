"""导出功能 - TXT 和 HTML 格式"""

import os
from PySide6.QtWidgets import QFileDialog


class ExportManager:
    @staticmethod
    def export_dialog(data_manager, parent=None):
        """弹出导出对话框"""
        path, fmt = QFileDialog.getSaveFileName(
            parent,
            "导出剪贴板历史",
            os.path.expanduser("~"),
            "文本文件 (*.txt);;HTML 文件 (*.html)",
        )
        if not path:
            return

        entries = data_manager.get_all_entries_for_export()
        if not entries:
            return

        if path.endswith(".html"):
            ExportManager._export_html(entries, path)
        else:
            ExportManager._export_txt(entries, path)

    @staticmethod
    def _export_txt(entries: list[dict], path: str):
        with open(path, "w", encoding="utf-8") as f:
            for e in entries:
                f.write("=" * 60 + "\n")
                f.write(f"{e['created_at']}")
                if e["is_pinned"]:
                    f.write("  [置顶]")
                f.write("\n")
                f.write("=" * 60 + "\n")
                if e["content_type"] == "text":
                    f.write(e.get("content_text", "") + "\n\n")
                else:
                    f.write(f"[图片 {e.get('image_size', '')}]\n\n")

    @staticmethod
    def _export_html(entries: list[dict], path: str):
        import base64

        parts = [
            "<!DOCTYPE html><html><head><meta charset='utf-8'>",
            "<title>剪贴板历史</title>",
            "<style>",
            "body{font-family:'Microsoft YaHei',sans-serif;background:#f2f6fa;padding:20px;}",
            ".card{background:#fff;border:1px solid #dce6f0;border-radius:8px;padding:16px;margin:10px 0;}",
            ".pinned{background:#eaf4fd;}",
            ".time{color:#95a5a6;font-size:12px;margin-bottom:8px;}",
            ".content{color:#2c3e50;white-space:pre-wrap;word-break:break-all;}",
            "img{max-width:400px;border-radius:4px;}",
            "</style></head><body><h2 style='color:#2c3e50'>剪贴板历史</h2>",
        ]

        for e in entries:
            cls = "card pinned" if e["is_pinned"] else "card"
            parts.append(f"<div class='{cls}'>")
            parts.append(f"<div class='time'>{e['created_at']}")
            if e["is_pinned"]:
                parts.append(" [置顶]")
            parts.append("</div>")

            if e["content_type"] == "text":
                text = e.get("content_text", "").replace("&", "&amp;").replace("<", "&lt;")
                parts.append(f"<div class='content'>{text}</div>")
            else:
                img = e.get("content_image") or e.get("thumbnail")
                if img:
                    b64 = base64.b64encode(img).decode("ascii")
                    parts.append(f"<img src='data:image/png;base64,{b64}' />")
                parts.append(f"<div class='content'>[图片 {e.get('image_size', '')}]</div>")
            parts.append("</div>")

        parts.append("</body></html>")
        with open(path, "w", encoding="utf-8") as f:
            f.write("".join(parts))
