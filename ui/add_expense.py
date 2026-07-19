"""新增记账页面"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QComboBox, QDateEdit, QTextEdit,
    QPushButton, QLabel, QMessageBox, QFrame
)
from PySide6.QtCore import Qt, QDate, QRegularExpression
from PySide6.QtGui import QRegularExpressionValidator, QDoubleValidator, QFont
from database import DatabaseManager


class AddExpensePage(QWidget):
    """新增记账页面"""

    def __init__(self, db: DatabaseManager):
        super().__init__()
        self.db = db
        self.init_ui()

    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)

        # ========== 标题 ==========
        title = QLabel("📝 新增记账")
        title.setObjectName("pageTitle")
        title_font = QFont("Microsoft YaHei", 16, QFont.Weight.Bold)
        title.setFont(title_font)
        layout.addWidget(title)
        layout.addSpacing(20)

        # ========== 表单卡片 ==========
        form_card = QFrame()
        form_card.setObjectName("formCard")
        form_layout = QVBoxLayout(form_card)
        form_layout.setContentsMargins(30, 25, 30, 25)

        # 使用 QFormLayout 排列
        form = QFormLayout()
        form.setSpacing(15)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

        # 1. 金额输入
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("请输入金额（元）")
        self.amount_input.setFixedHeight(36)
        self.amount_input.setFixedWidth(250)
        # 限制只能输入数字和小数点
        validator = QRegularExpressionValidator(QRegularExpression(r"^\d+(\.\d{0,2})?$"))
        self.amount_input.setValidator(validator)
        amount_widget = QWidget()
        amount_layout = QHBoxLayout(amount_widget)
        amount_layout.setContentsMargins(0, 0, 0, 0)
        amount_layout.addWidget(self.amount_input)
        amount_layout.addWidget(QLabel("元"))
        amount_layout.addStretch()
        form.addRow("💰 金额：", amount_widget)

        # 2. 一级分类
        self.parent_combo = QComboBox()
        self.parent_combo.setFixedHeight(36)
        self.parent_combo.setFixedWidth(250)
        self.parent_combo.currentIndexChanged.connect(self.on_parent_changed)
        form.addRow("📂 一级分类：", self.parent_combo)

        # 3. 二级分类
        self.sub_combo = QComboBox()
        self.sub_combo.setFixedHeight(36)
        self.sub_combo.setFixedWidth(250)
        form.addRow("📁 二级分类：", self.sub_combo)

        # 4. 日期
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setDisplayFormat("yyyy-MM-dd")
        self.date_input.setFixedHeight(36)
        self.date_input.setFixedWidth(250)
        form.addRow("📅 日期：", self.date_input)

        # 5. 备注
        self.note_input = QTextEdit()
        self.note_input.setPlaceholderText("可选：输入备注信息……")
        self.note_input.setFixedHeight(80)
        self.note_input.setFixedWidth(350)
        self.note_input.setObjectName("noteInput")
        form.addRow("📝 备注：", self.note_input)

        form_layout.addLayout(form)

        # 6. 保存按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.save_btn = QPushButton("✅  保存记录")
        self.save_btn.setObjectName("saveBtn")
        self.save_btn.setFixedHeight(42)
        self.save_btn.setFixedWidth(180)
        self.save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.save_btn.clicked.connect(self.save_expense)
        btn_layout.addWidget(self.save_btn)
        btn_layout.addStretch()

        form_layout.addSpacing(10)
        form_layout.addLayout(btn_layout)

        layout.addWidget(form_card)
        layout.addStretch()

        # 加载分类数据
        self.load_categories()

    def load_categories(self):
        """加载一级分类下拉框"""
        self.parent_combo.clear()
        self.parent_combo.addItem("-- 请选择一级分类 --", None)
        parents = self.db.get_parent_categories()
        for cat in parents:
            self.parent_combo.addItem(cat.name, cat.id)

    def on_parent_changed(self, index: int):
        """一级分类切换时加载对应的二级分类"""
        self.sub_combo.clear()
        parent_id = self.parent_combo.currentData()
        if parent_id is None:
            self.sub_combo.addItem("-- 请先选择一级分类 --", None)
            return
        subs = self.db.get_subcategories(parent_id)
        for cat in subs:
            self.sub_combo.addItem(cat.name, cat.id)

    def save_expense(self):
        """保存记账记录"""
        # 验证金额
        amount_text = self.amount_input.text().strip()
        if not amount_text:
            QMessageBox.warning(self, "提示", "请输入金额")
            self.amount_input.setFocus()
            return
        try:
            amount = float(amount_text)
            if amount <= 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "提示", "金额格式不正确，请输入正数")
            self.amount_input.setFocus()
            return

        # 验证分类
        category_id = self.sub_combo.currentData()
        if category_id is None:
            QMessageBox.warning(self, "提示", "请选择完整的分类（一级 + 二级）")
            return

        # 日期
        date_str = self.date_input.date().toString("yyyy-MM-dd")

        # 备注
        note = self.note_input.toPlainText().strip()

        # 保存
        try:
            record_id = self.db.add_expense(amount, category_id, date_str, note)
            QMessageBox.information(self, "成功", f"✅ 记账成功！金额：{amount:.2f} 元")
            # 清空输入
            self.amount_input.clear()
            self.parent_combo.setCurrentIndex(0)
            self.sub_combo.clear()
            self.date_input.setDate(QDate.currentDate())
            self.note_input.clear()
            self.amount_input.setFocus()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存失败：{str(e)}")
