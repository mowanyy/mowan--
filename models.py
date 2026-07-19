"""数据模型定义"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class Category:
    """分类模型"""
    id: int
    name: str
    level: int  # 1=一级分类, 2=二级分类
    parent_id: Optional[int] = None  # 二级分类所属的一级分类ID


@dataclass
class Expense:
    """记账记录模型"""
    id: int
    amount: float
    category_id: int
    date: str  # YYYY-MM-DD
    note: str = ""
    category_name: str = ""  # 二级分类名称（联表查询填充）
    parent_category_name: str = ""  # 一级分类名称（联表查询填充）
    created_at: str = ""
