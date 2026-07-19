"""主窗口：顶部标题 + 导航标签 + 内容区域"""

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QStackedWidget, QLabel, QApplication, QMessageBox
)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import QStyle
import os

from ui.add_expense import AddExpensePage
from ui.expense_list import ExpenseListPage
from ui.statistics import StatisticsPage
from database import DatabaseManager


class MainWindow(QMainWindow):
    """应用主窗口"""

    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.init_ui()
        self.load_style()

    def init_ui(self):
        """初始化界面"""
        self.setWindowTitle("墨晚记账")
        self.setMinimumSize(900, 650)
        self.setWindowIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon))

        # 中央部件
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # ========== 顶部标题栏 ==========
        header = QWidget()
        header.setObjectName("header")
        header.setFixedHeight(60)
        header_layout = QHBoxLayout(header)
        header_layout.setContentsMargins(20, 0, 20, 0)

        title_label = QLabel("📒 墨晚记账")
        title_font = QFont("Microsoft YaHei", 18, QFont.Weight.Bold)
        title_label.setFont(title_font)
        title_label.setObjectName("titleLabel")

        header_layout.addWidget(title_label)
        header_layout.addStretch()

        main_layout.addWidget(header)

        # ========== 导航栏 ==========
        nav_bar = QWidget()
        nav_bar.setObjectName("navBar")
        nav_bar.setFixedHeight(48)
        nav_layout = QHBoxLayout(nav_bar)
        nav_layout.setContentsMargins(20, 0, 20, 0)
        nav_layout.setSpacing(2)

        self.btn_add = QPushButton("  新增记账")
        self.btn_list = QPushButton("  账单列表")
        self.btn_stats = QPushButton("  统计图表")

        nav_buttons = [self.btn_add, self.btn_list, self.btn_stats]
        for btn in nav_buttons:
            btn.setObjectName("navBtn")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setFixedHeight(36)
            nav_layout.addWidget(btn)

        nav_layout.addStretch()

        # 当前月份显示
        self.month_label = QLabel()
        self.month_label.setObjectName("monthLabel")
        nav_layout.addWidget(self.month_label)

        main_layout.addWidget(nav_bar)

        # ========== 内容区域（页面切换） ==========
        self.content_stack = QStackedWidget()
        self.content_stack.setObjectName("contentStack")

        self.page_add = AddExpensePage(self.db)
        self.page_list = ExpenseListPage(self.db)
        self.page_stats = StatisticsPage(self.db)

        self.content_stack.addWidget(self.page_add)   # index 0
        self.content_stack.addWidget(self.page_list)  # index 1
        self.content_stack.addWidget(self.page_stats) # index 2

        main_layout.addWidget(self.content_stack, 1)  # stretch=1 占满剩余空间

        # ========== 底部状态栏 ==========
        status_bar = QWidget()
        status_bar.setObjectName("statusBar")
        status_bar.setFixedHeight(28)
        status_layout = QHBoxLayout(status_bar)
        status_layout.setContentsMargins(15, 0, 15, 0)
        self.status_label = QLabel("就绪")
        self.status_label.setObjectName("statusLabel")
        status_layout.addWidget(self.status_label)
        status_layout.addStretch()
        main_layout.addWidget(status_bar)

        # ========== 信号连接 ==========
        self.btn_add.clicked.connect(lambda: self.switch_page(0))
        self.btn_list.clicked.connect(lambda: self.switch_page(1))
        self.btn_stats.clicked.connect(lambda: self.switch_page(2))

        # 默认选中新增记账
        self.switch_page(0)

    def switch_page(self, index: int):
        """切换页面"""
        self.content_stack.setCurrentIndex(index)
        btns = [self.btn_add, self.btn_list, self.btn_stats]
        for i, btn in enumerate(btns):
            btn.setChecked(i == index)
        # 切换到列表或统计时刷新数据
        if index == 1:
            self.page_list.refresh()
        elif index == 2:
            self.page_stats.refresh()

    def load_style(self):
        """加载 QSS 样式表"""
        style_path = os.path.join(os.path.dirname(__file__), "..", "resources", "styles", "style.qss")
        style_path = os.path.normpath(style_path)
        if os.path.exists(style_path):
            with open(style_path, "r", encoding="utf-8") as f:
                self.setStyleSheet(f.read())

    def set_status(self, text: str):
        """设置状态栏文字"""
        self.status_label.setText(text)
