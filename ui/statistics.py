"""统计图表页面"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QComboBox,
    QLabel, QFrame
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib
from datetime import datetime
from typing import List, Tuple

from database import DatabaseManager

# 设置 matplotlib 支持中文
matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
matplotlib.rcParams["axes.unicode_minus"] = False


class StatisticsPage(QWidget):
    """统计图表页面"""

    def __init__(self, db: DatabaseManager):
        super().__init__()
        self.db = db
        self.init_ui()

    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # ========== 标题和筛选 ==========
        top_layout = QHBoxLayout()

        title = QLabel("📊 统计图表")
        title.setObjectName("pageTitle")
        title.setFont(QFont("Microsoft YaHei", 16, QFont.Weight.Bold))
        top_layout.addWidget(title)
        top_layout.addStretch()

        top_layout.addWidget(QLabel("选择月份："))
        self.month_combo = QComboBox()
        self.month_combo.setFixedHeight(32)
        self.month_combo.setFixedWidth(120)
        self.month_combo.currentIndexChanged.connect(self.on_month_changed)
        top_layout.addWidget(self.month_combo)

        layout.addLayout(top_layout)
        layout.addSpacing(10)

        # ========== 图表区域 ==========
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(20)

        # 饼图
        pie_card = QFrame()
        pie_card.setObjectName("chartCard")
        pie_layout = QVBoxLayout(pie_card)
        pie_label = QLabel("📂 分类支出占比")
        pie_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        pie_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pie_layout.addWidget(pie_label)

        self.pie_figure = Figure(figsize=(5, 4), dpi=100)
        self.pie_canvas = FigureCanvas(self.pie_figure)
        pie_layout.addWidget(self.pie_canvas)
        charts_layout.addWidget(pie_card)

        # 柱状图
        bar_card = QFrame()
        bar_card.setObjectName("chartCard")
        bar_layout = QVBoxLayout(bar_card)
        bar_label = QLabel("📈 每日支出趋势")
        bar_label.setFont(QFont("Microsoft YaHei", 12, QFont.Weight.Bold))
        bar_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        bar_layout.addWidget(bar_label)

        self.bar_figure = Figure(figsize=(5, 4), dpi=100)
        self.bar_canvas = FigureCanvas(self.bar_figure)
        bar_layout.addWidget(self.bar_canvas)
        charts_layout.addWidget(bar_card)

        layout.addLayout(charts_layout, 1)

        # ========== 底部提示 ==========
        self.info_label = QLabel("💡 提示：选择月份后自动更新图表")
        self.info_label.setObjectName("infoLabel")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.info_label)

    def refresh(self):
        """刷新统计图表"""
        # 更新月份选项
        self.update_month_combo()

        year, month = self.get_selected_month()

        # 获取统计数据
        category_stats = self.db.get_monthly_stats_by_category(year, month)
        daily_stats = self.db.get_daily_stats(year, month)

        total = sum(v for _, v in category_stats)

        if total == 0:
            self.info_label.setText(f"📭 {year}年{month}月暂无数据，去「新增记账」添加一些记录吧！")
            self.pie_figure.clear()
            self.bar_figure.clear()
            self.pie_canvas.draw()
            self.bar_canvas.draw()
            return

        # 更新信息
        self.info_label.setText(
            f"📊 {year}年{month}月 总支出：{total:.2f} 元 | "
            f"共 {len(category_stats)} 个分类，{len(daily_stats)} 天有记录"
        )

        # 绘制饼图
        self.draw_pie_chart(category_stats, total)

        # 绘制柱状图
        self.draw_bar_chart(daily_stats)

    def draw_pie_chart(self, data: List[Tuple[str, float]], total: float):
        """绘制分类占比饼图"""
        self.pie_figure.clear()
        ax = self.pie_figure.add_subplot(111)

        if not data:
            ax.text(0.5, 0.5, "暂无数据", ha="center", va="center", fontsize=14)
            self.pie_canvas.draw()
            return

        labels = [item[0] for item in data]
        values = [item[1] for item in data]

        # 如果分类太多，合并小分类
        colors = plt_cmap = None
        wedges, texts, autotexts = ax.pie(
            values, labels=None, autopct="%1.1f%%",
            startangle=90, pctdistance=0.75,
            textprops={"fontsize": 9}
        )
        # 美化百分比文字
        for t in autotexts:
            t.set_fontsize(8)

        # 图例放在右侧
        legend_labels = [f"{l} ({v:.1f}元)" for l, v in data]
        ax.legend(
            wedges, legend_labels,
            title="分类",
            loc="center left",
            bbox_to_anchor=(1, 0, 0.5, 1),
            fontsize=8
        )

        ax.set_title(f"月度支出分布（总计 {total:.1f} 元）", fontsize=11, fontweight="bold")
        self.pie_figure.tight_layout()
        self.pie_canvas.draw()

    def draw_bar_chart(self, data: List[Tuple[str, float]]):
        """绘制每日支出柱状图"""
        self.bar_figure.clear()
        ax = self.bar_figure.add_subplot(111)

        if not data:
            ax.text(0.5, 0.5, "暂无数据", ha="center", va="center", fontsize=14)
            self.bar_canvas.draw()
            return

        dates = [item[0].split("-")[2] + "日" for item in data]  # 只显示日期
        values = [item[1] for item in data]

        colors = ["#3498db"] * len(data)
        bars = ax.bar(range(len(data)), values, color=colors, width=0.6)

        # 在每个柱子上标出金额
        for bar, val in zip(bars, values):
            ax.text(
                bar.get_x() + bar.get_width() / 2, bar.get_height() + max(values) * 0.01,
                f"{val:.0f}", ha="center", va="bottom", fontsize=7
            )

        ax.set_xticks(range(len(data)))
        ax.set_xticklabels(dates, fontsize=8, rotation=45)
        ax.set_ylabel("金额（元）", fontsize=9)
        ax.set_title("每日支出趋势", fontsize=11, fontweight="bold")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.set_xlim(-0.5, len(data) - 0.5)

        self.bar_figure.tight_layout()
        self.bar_canvas.draw()

    def update_month_combo(self):
        """更新月份下拉框"""
        current_text = self.month_combo.currentText()

        self.month_combo.blockSignals(True)
        self.month_combo.clear()

        # 获取有数据的月份
        months = self.db.get_available_months()

        # 如果没有数据，添加当前月份
        if not months:
            now = datetime.now()
            months = [(now.year, now.month)]

        for year, month in months:
            self.month_combo.addItem(f"{year}年{month}月", (year, month))

        self.month_combo.blockSignals(False)

        # 恢复选中或默认选第一个
        if current_text:
            idx = self.month_combo.findText(current_text)
            if idx >= 0:
                self.month_combo.setCurrentIndex(idx)
        elif self.month_combo.count() > 0:
            # 默认选中最新月份
            pass  # 默认就是第一个

    def get_selected_month(self) -> tuple:
        """获取当前选中的年月"""
        data = self.month_combo.currentData()
        if data:
            return data
        now = datetime.now()
        return (now.year, now.month)

    def on_month_changed(self, index: int):
        """月份切换时刷新"""
        self.refresh()
