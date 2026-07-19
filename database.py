"""SQLite 数据库操作封装"""

import sqlite3
import os
from typing import List, Optional, Tuple
from models import Category, Expense


# 数据库文件路径（放在项目 data 目录下）
DB_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DB_PATH = os.path.join(DB_DIR, "mowan.db")


def get_connection() -> sqlite3.Connection:
    """获取数据库连接"""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ==================== 完整的二级分类种子数据 ====================

CATEGORIES = [
    # 一级分类（parent_id = None）
    (1, "餐饮饮食", 1, None),
    (2, "交通出行", 1, None),
    (3, "居住生活", 1, None),
    (4, "购物消费", 1, None),
    (5, "娱乐休闲", 1, None),
    (6, "医疗健康", 1, None),
    (7, "学习提升", 1, None),
    (8, "人情社交", 1, None),
    (9, "通讯网络", 1, None),
    (10, "其他", 1, None),
    # 二级分类
    (11, "三餐主食", 2, 1),
    (12, "零食饮料", 2, 1),
    (13, "外卖点餐", 2, 1),
    (14, "水果生鲜", 2, 1),
    (21, "公共交通", 2, 2),
    (22, "打车/网约车", 2, 2),
    (23, "加油充电", 2, 2),
    (24, "停车费", 2, 2),
    (25, "车辆保养", 2, 2),
    (31, "房租/房贷", 2, 3),
    (32, "水电燃气", 2, 3),
    (33, "物业费", 2, 3),
    (34, "家居用品", 2, 3),
    (41, "服装鞋帽", 2, 4),
    (42, "美妆护肤", 2, 4),
    (43, "数码电子", 2, 4),
    (44, "日用百货", 2, 4),
    (51, "影视会员", 2, 5),
    (52, "游戏充值", 2, 5),
    (53, "运动健身", 2, 5),
    (54, "旅游度假", 2, 5),
    (61, "看病就医", 2, 6),
    (62, "药品购买", 2, 6),
    (63, "体检", 2, 6),
    (64, "医疗保险", 2, 6),
    (71, "书籍购买", 2, 7),
    (72, "课程培训", 2, 7),
    (73, "学习用品", 2, 7),
    (81, "聚餐请客", 2, 8),
    (82, "红包礼金", 2, 8),
    (83, "孝敬父母", 2, 8),
    (91, "手机话费", 2, 9),
    (92, "网络宽带", 2, 9),
    (101, "其他支出", 2, 10),
]


class DatabaseManager:
    """数据库管理器"""

    def __init__(self):
        self.init_db()

    def init_db(self):
        """初始化数据库：建表 + 种子数据"""
        conn = get_connection()
        cursor = conn.cursor()

        # 建表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                level INTEGER NOT NULL,
                parent_id INTEGER,
                FOREIGN KEY (parent_id) REFERENCES categories(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS expenses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                category_id INTEGER NOT NULL,
                date TEXT NOT NULL,
                note TEXT DEFAULT '',
                created_at TEXT DEFAULT (datetime('now','localtime')),
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        """)

        # 检查是否已有分类数据，没有则插入种子数据
        cursor.execute("SELECT COUNT(*) FROM categories")
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                "INSERT INTO categories (id, name, level, parent_id) VALUES (?, ?, ?, ?)",
                CATEGORIES
            )

        conn.commit()
        conn.close()

    # ==================== 分类查询 ====================

    def get_parent_categories(self) -> List[Category]:
        """获取所有一级分类"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, level, parent_id FROM categories WHERE level = 1 ORDER BY id")
        rows = cursor.fetchall()
        conn.close()
        return [Category(id=r["id"], name=r["name"], level=r["level"], parent_id=r["parent_id"]) for r in rows]

    def get_subcategories(self, parent_id: int) -> List[Category]:
        """获取指定一级分类下的所有二级分类"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, level, parent_id FROM categories WHERE parent_id = ? ORDER BY id",
            (parent_id,)
        )
        rows = cursor.fetchall()
        conn.close()
        return [Category(id=r["id"], name=r["name"], level=r["level"], parent_id=r["parent_id"]) for r in rows]

    def get_category_by_id(self, category_id: int) -> Optional[Category]:
        """根据 ID 获取分类"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, name, level, parent_id FROM categories WHERE id = ?",
            (category_id,)
        )
        r = cursor.fetchone()
        conn.close()
        if r:
            return Category(id=r["id"], name=r["name"], level=r["level"], parent_id=r["parent_id"])
        return None

    # ==================== 记账记录 CRUD ====================

    def add_expense(self, amount: float, category_id: int, date: str, note: str = "") -> int:
        """新增记账记录，返回记录 ID"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO expenses (amount, category_id, date, note) VALUES (?, ?, ?, ?)",
            (amount, category_id, date, note)
        )
        conn.commit()
        record_id = cursor.lastrowid
        conn.close()
        return record_id

    def get_expenses(self, year: int, month: int) -> List[Expense]:
        """获取指定月份的记账记录（按日期倒序）"""
        conn = get_connection()
        cursor = conn.cursor()
        date_prefix = f"{year:04d}-{month:02d}%"
        cursor.execute("""
            SELECT e.id, e.amount, e.category_id, e.date, e.note, e.created_at,
                   c.name AS category_name, p.name AS parent_category_name
            FROM expenses e
            JOIN categories c ON e.category_id = c.id
            JOIN categories p ON c.parent_id = p.id
            WHERE e.date LIKE ?
            ORDER BY e.date DESC, e.id DESC
        """, (date_prefix,))
        rows = cursor.fetchall()
        conn.close()
        return [
            Expense(
                id=r["id"],
                amount=r["amount"],
                category_id=r["category_id"],
                category_name=r["category_name"],
                parent_category_name=r["parent_category_name"],
                date=r["date"],
                note=r["note"] or "",
                created_at=r["created_at"]
            )
            for r in rows
        ]

    def get_expense_by_id(self, expense_id: int) -> Optional[Expense]:
        """根据 ID 获取单条记录"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT e.id, e.amount, e.category_id, e.date, e.note, e.created_at,
                   c.name AS category_name, p.name AS parent_category_name
            FROM expenses e
            JOIN categories c ON e.category_id = c.id
            JOIN categories p ON c.parent_id = p.id
            WHERE e.id = ?
        """, (expense_id,))
        r = cursor.fetchone()
        conn.close()
        if r:
            return Expense(
                id=r["id"], amount=r["amount"], category_id=r["category_id"],
                category_name=r["category_name"], parent_category_name=r["parent_category_name"],
                date=r["date"], note=r["note"] or "", created_at=r["created_at"]
            )
        return None

    def update_expense(self, expense_id: int, amount: float, category_id: int, date: str, note: str):
        """更新记账记录"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE expenses SET amount=?, category_id=?, date=?, note=? WHERE id=?",
            (amount, category_id, date, note, expense_id)
        )
        conn.commit()
        conn.close()

    def delete_expense(self, expense_id: int):
        """删除记账记录"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
        conn.commit()
        conn.close()

    # ==================== 统计查询 ====================

    def get_monthly_stats_by_category(self, year: int, month: int) -> List[Tuple[str, float]]:
        """按月统计每个一级分类的支出总额"""
        conn = get_connection()
        cursor = conn.cursor()
        date_prefix = f"{year:04d}-{month:02d}%"
        cursor.execute("""
            SELECT p.name, SUM(e.amount) as total
            FROM expenses e
            JOIN categories c ON e.category_id = c.id
            JOIN categories p ON c.parent_id = p.id
            WHERE e.date LIKE ?
            GROUP BY p.id
            ORDER BY total DESC
        """, (date_prefix,))
        rows = cursor.fetchall()
        conn.close()
        return [(r["name"], r["total"]) for r in rows]

    def get_daily_stats(self, year: int, month: int) -> List[Tuple[str, float]]:
        """按月统计每日支出总额"""
        conn = get_connection()
        cursor = conn.cursor()
        date_prefix = f"{year:04d}-{month:02d}%"
        cursor.execute("""
            SELECT e.date, SUM(e.amount) as total
            FROM expenses e
            WHERE e.date LIKE ?
            GROUP BY e.date
            ORDER BY e.date
        """, (date_prefix,))
        rows = cursor.fetchall()
        conn.close()
        return [(r["date"], r["total"]) for r in rows]

    def get_available_months(self) -> List[Tuple[int, int]]:
        """获取有记账数据的年月列表（倒序）"""
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT DISTINCT CAST(strftime('%Y', date) AS INTEGER) AS year,
                            CAST(strftime('%m', date) AS INTEGER) AS month
            FROM expenses
            ORDER BY year DESC, month DESC
        """)
        rows = cursor.fetchall()
        conn.close()
        return [(r["year"], r["month"]) for r in rows]
