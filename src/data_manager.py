"""SQLite 数据管理 - 所有数据库操作的唯一入口"""

import os
import sqlite3
from datetime import datetime, timedelta

from src.config import DB_PATH


class DataManager:
    def __init__(self, db_path: str = DB_PATH):
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._conn = sqlite3.connect(db_path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA foreign_keys=ON")
        self._init_schema()

    def _init_schema(self):
        self._conn.executescript("""
            CREATE TABLE IF NOT EXISTS clipboard_entries (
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

            CREATE INDEX IF NOT EXISTS idx_main_list
                ON clipboard_entries(is_pinned DESC, created_at DESC);

            CREATE INDEX IF NOT EXISTS idx_expires
                ON clipboard_entries(expires_at)
                WHERE is_pinned = 0;

            CREATE VIRTUAL TABLE IF NOT EXISTS entries_fts USING fts5(
                content_text,
                preview_text,
                content='clipboard_entries',
                content_rowid='id',
                tokenize='unicode61'
            );

            CREATE TRIGGER IF NOT EXISTS entries_ai AFTER INSERT ON clipboard_entries BEGIN
                INSERT INTO entries_fts(rowid, content_text, preview_text)
                VALUES (new.id, new.content_text, new.preview_text);
            END;

            CREATE TRIGGER IF NOT EXISTS entries_ad AFTER DELETE ON clipboard_entries BEGIN
                INSERT INTO entries_fts(entries_fts, rowid, content_text, preview_text)
                VALUES ('delete', old.id, old.content_text, old.preview_text);
            END;

            CREATE TRIGGER IF NOT EXISTS entries_au AFTER UPDATE ON clipboard_entries BEGIN
                INSERT INTO entries_fts(entries_fts, rowid, content_text, preview_text)
                VALUES ('delete', old.id, old.content_text, old.preview_text);
                INSERT INTO entries_fts(rowid, content_text, preview_text)
                VALUES (new.id, new.content_text, new.preview_text);
            END;
        """)
        self._conn.commit()

    def add_entry(self, content_type: str, content_text: str | None,
                  content_image: bytes | None, preview_text: str,
                  thumbnail: bytes | None, image_size: str | None,
                  retention_days: int) -> int | None:
        """添加一条记录。返回新记录的 ID，如果被去重则返回 None。"""
        expires_at = (datetime.now() + timedelta(days=retention_days)).strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        # 去重检查：查找最近1分钟内相同内容的记录
        one_min_ago = (datetime.now() - timedelta(seconds=60)).strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        if content_type == "text":
            row = self._conn.execute(
                """SELECT id FROM clipboard_entries
                   WHERE content_type='text' AND content_text=?
                     AND created_at >= ? AND created_at <= datetime('now', 'localtime')
                   ORDER BY created_at DESC LIMIT 1""",
                (content_text, one_min_ago),
            ).fetchone()
            if row:
                # 去重：提到最前
                self._conn.execute(
                    "UPDATE clipboard_entries SET created_at=datetime('now', 'localtime') WHERE id=?",
                    (row["id"],),
                )
                self._conn.commit()
                return None
        else:
            row = self._conn.execute(
                """SELECT id, content_image FROM clipboard_entries
                   WHERE content_type='image'
                     AND created_at >= ? AND created_at <= datetime('now', 'localtime')
                   ORDER BY created_at DESC""",
                (one_min_ago,),
            ).fetchall()
            for r in row:
                if r["content_image"] == content_image:
                    self._conn.execute(
                        "UPDATE clipboard_entries SET created_at=datetime('now', 'localtime') WHERE id=?",
                        (r["id"],),
                    )
                    self._conn.commit()
                    return None

        cursor = self._conn.execute(
            """INSERT INTO clipboard_entries
               (content_type, content_text, content_image, image_size,
                preview_text, thumbnail, expires_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (content_type, content_text, content_image, image_size,
             preview_text, thumbnail, expires_at),
        )
        self._conn.commit()
        return cursor.lastrowid

    def get_entries(self, offset: int = 0, limit: int = 50,
                    search: str | None = None) -> list[dict]:
        """分页查询。支持 FTS5 搜索。"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        if search and search.strip():
            query = """
                SELECT ce.id, ce.content_type, ce.preview_text, ce.thumbnail,
                       ce.image_size, ce.is_pinned, ce.created_at
                FROM clipboard_entries ce
                JOIN entries_fts fts ON ce.id = fts.rowid
                WHERE entries_fts MATCH ?
                  AND (ce.expires_at > ? OR ce.is_pinned = 1)
                ORDER BY ce.is_pinned DESC, rank
                LIMIT ? OFFSET ?
            """
            # FTS5 MATCH 语法：用 * 做前缀匹配
            search_term = " OR ".join(
                f'"{self._escape_fts5(w)}"*' for w in search.strip().split() if w
            )
            rows = self._conn.execute(
                query, (search_term, now, limit, offset)
            ).fetchall()
        else:
            query = """
                SELECT id, content_type, preview_text, thumbnail,
                       image_size, is_pinned, created_at
                FROM clipboard_entries
                WHERE expires_at > ? OR is_pinned = 1
                ORDER BY is_pinned DESC, created_at DESC
                LIMIT ? OFFSET ?
            """
            rows = self._conn.execute(query, (now, limit, offset)).fetchall()

        return [dict(r) for r in rows]

    def get_entry_by_id(self, entry_id: int) -> dict | None:
        row = self._conn.execute(
            "SELECT * FROM clipboard_entries WHERE id=?", (entry_id,)
        ).fetchone()
        return dict(row) if row else None

    def get_full_image(self, entry_id: int) -> bytes | None:
        """获取图片的完整原始数据，用于写回剪贴板"""
        row = self._conn.execute(
            "SELECT content_image, thumbnail FROM clipboard_entries WHERE id=?",
            (entry_id,),
        ).fetchone()
        if row is None:
            return None
        return row["content_image"] or row["thumbnail"]

    def delete_entry(self, entry_id: int):
        self._conn.execute("DELETE FROM clipboard_entries WHERE id=?", (entry_id,))
        self._conn.commit()

    def toggle_pin(self, entry_id: int) -> bool:
        """切换置顶状态，返回新状态"""
        row = self._conn.execute(
            "SELECT is_pinned FROM clipboard_entries WHERE id=?", (entry_id,)
        ).fetchone()
        if row is None:
            return False
        new_state = 0 if row["is_pinned"] else 1
        self._conn.execute(
            "UPDATE clipboard_entries SET is_pinned=? WHERE id=?",
            (new_state, entry_id),
        )
        self._conn.commit()
        return bool(new_state)

    def cleanup_expired(self) -> int:
        """清理过期记录（跳过置顶条目）。返回删除数量。"""
        cursor = self._conn.execute(
            """DELETE FROM clipboard_entries
               WHERE is_pinned = 0
                 AND expires_at <= datetime('now', 'localtime')"""
        )
        self._conn.commit()
        return cursor.rowcount

    def get_total_count(self, search: str | None = None) -> int:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        if search and search.strip():
            search_term = " OR ".join(
                f'"{self._escape_fts5(w)}"*' for w in search.strip().split() if w
            )
            row = self._conn.execute(
                """SELECT COUNT(*) as cnt FROM clipboard_entries ce
                   JOIN entries_fts fts ON ce.id = fts.rowid
                   WHERE entries_fts MATCH ?
                     AND (ce.expires_at > ? OR ce.is_pinned = 1)""",
                (search_term, now),
            ).fetchone()
        else:
            row = self._conn.execute(
                """SELECT COUNT(*) as cnt FROM clipboard_entries
                   WHERE expires_at > ? OR is_pinned = 1""",
                (now,),
            ).fetchone()
        return row["cnt"]

    def get_all_entries_for_export(self) -> list[dict]:
        """获取所有有效记录用于导出"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        rows = self._conn.execute(
            """SELECT * FROM clipboard_entries
               WHERE expires_at > ? OR is_pinned = 1
               ORDER BY is_pinned DESC, created_at DESC""",
            (now,),
        ).fetchall()
        return [dict(r) for r in rows]

    @staticmethod
    def _escape_fts5(word: str) -> str:
        """转义 FTS5 特殊字符，防止搜索语法错误"""
        return word.replace('"', '""')

    def close(self):
        self._conn.close()
