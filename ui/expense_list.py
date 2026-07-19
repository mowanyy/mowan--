"""账单列表页面"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QPushButton, QComboBox, QLabel,
    QHeaderView, QMessageBox, QDialog, QFormLayout,
    QLineEdit, QDateEdit, QDialogButtonBox, QFrame,
    QAbstractItemView, QFileDialog
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QFont, QColor
import csv
import os
from datetime import datetime

from database import DatabaseManager


class EditExpenseDialog(QDialog):
    """编辑记账记录对话框"""

    def __init__(self, db: DatabaseManager, expense_id: int, parent=None):
        super().__init__(parent)
        self.db = db
        self.expense_id = expense_id
        self.expense = db.get_expense_by_id(expense_id)
        if not self.expense:
            QMessageBox.critical(self, "错误", "未找到该记录")
            self.reject()
            return
        self.init_ui()

    def init_ui(self):
        """初始化编辑对话框"""
        self.setWindowTitle("编辑记账")
        self.setMinimumWidth(400)

        layout = QVBoxLayout(self)

        # 标题
        title = QLabel("✏️ 编辑记账记录")
        title.setFont(QFont("Microsoft YaHei", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        layout.addSpacing(15)

        form = QFormLayout()
        form.setSpacing(12)

        # 金额
        self.amount_input = QLineEdit()
        self.amount_input.setText(f"{self.expense.amount:.2f}")
        self.amount_input.setFixedHeight(32)
        form.addRow("金额（元）：", self.amount_input)

        # 一级分类
        self.parent_combo = QComboBox()
        self.parent_combo.setFixedHeight(32)
        parents = self.db.get_parent_categories()
        self.parent_combo.currentIndexChanged.connect(self.on_parent_changed)
        selected_parent_idx = 0
        for i, cat in enumerate(parents):
            self.parent_combo.addItem(cat.name, cat.id)
            if cat.name == self.expense.parent_category_name:
                selected_parent_idx = i
        form.addRow("一级分类：", self.parent_combo)

        # 二级分类
        self.sub_combo = QComboBox()
        self.sub_combo.setFixedHeight(32)
        form.addRow("二级分类：", self.sub_combo)

        # 日期
        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("yyyy-MM-dd")
        self.date_input.setDate(QDate.fromString(self.expense.date, "yyyy-MM-dd"))
        self.date_input.setFixedHeight(32)
        form.addRow("日期：", self.date_input)

        # 备注
        self.note_input = QLineEdit()
        self.note_input.setText(self.expense.note)
        self.note_input.setFixedHeight(32)
        form.addRow("备注：", self.note_input)

        layout.addLayout(form)
        layout.addSpacing(15)

        # 按钮
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.save)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        # 选中正确的一级分类（触发生成子分类）
        self.parent_combo.setCurrentIndex(selected_parent_idx)

        # 选中正确的二级分类
        for i in range(self.sub_combo.count()):
            if self.sub_combo.itemData(i) == self.expense.category_id:
                self.sub_combo.setCurrentIndex(i)
                break

    def on_parent_changed(self, index: int):
        """一级分类切换时加载对应的二级分类"""
        self.sub_combo.clear()
        parent_id = self.parent_combo.currentData()
        if parent_id is None:
            return
        subs = self.db.get_subcategories(parent_id)
        for cat in subs:
            self.sub_combo.addItem(cat.name, cat.id)

    def save(self):
        """保存编辑"""
        try:
            amount = float(self.amount_input.text())
            if amount <= 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "提示", "金额格式不正确")
            return

        category_id = self.sub_combo.currentData()
        if category_id is None:
            QMessageBox.warning(self, "提示", "请选择完整分类")
            return

        date_str = self.date_input.date().toString("yyyy-MM-dd")
        note = self.note_input.text().strip()

        self.db.update_expense(self.expense_id, amount, category_id, date_str, note)
        QMessageBox.information(self, "成功", "✅ 记录已更新")
        self.accept()


class ExpenseListPage(QWidget):
    """账单列表页面"""

    def __init__(self, db: DatabaseManager):
        super().__init__()
        self.db = db
        self.init_ui()

    def init_ui(self):
        """初始化界面"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        # ========== 顶部标题和筛选 ==========
        top_layout = QHBoxLayout()

        title = QLabel("📋 账单列表")
        title.setObjectName("pageTitle")
        title.setFont(QFont("Microsoft YaHei", 16, QFont.Weight.Bold))
        top_layout.addWidget(title)
        top_layout.addStretch()

        # 月份筛选
        top_layout.addWidget(QLabel("筛选月份："))
        self.month_combo = QComboBox()
        self.month_combo.setFixedHeight(32)
        self.month_combo.setFixedWidth(120)
        self.month_combo.currentIndexChanged.connect(self.on_month_changed)
        top_layout.addWidget(self.month_combo)

        # 刷新按钮
        self.refresh_btn = QPushButton("🔄 刷新")
        self.refresh_btn.setObjectName("actionBtn")
        self.refresh_btn.setFixedHeight(32)
        self.refresh_btn.clicked.connect(self.refresh)
        top_layout.addWidget(self.refresh_btn)

        # 导出按钮
        self.export_btn = QPushButton("📤 导出 CSV")
        self.export_btn.setObjectName("actionBtn")
        self.export_btn.setFixedHeight(32)
        self.export_btn.clicked.connect(self.export_csv)
        top_layout.addWidget(self.export_btn)

        layout.addLayout(top_layout)
        layout.addSpacing(10)

        # ========== 统计摘要 ==========
        self.summary_label = QLabel()
        self.summary_label.setObjectName("summaryLabel")
        layout.addWidget(self.summary_label)
        layout.addSpacing(5)

        # ========== 表格 ==========
        self.table = QTableWidget()
        self.table.setObjectName("expenseTable")
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["日期", "一级分类", "二级分类", "金额（元）", "备注", "操作"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(True)

        layout.addWidget(self.table, 1)

    def refresh(self):
        """刷新账单列表"""
        # 更新月份下拉框
        self.update_month_combo()

        # 获取当前选中的年月
        year, month = self.get_selected_month()
        expenses = self.db.get_expenses(year, month)

        # 更新摘要
        total = sum(e.amount for e in expenses)
        self.summary_label.setText(
            f"📊 {year}年{month}月 共 <b>{len(expenses)}</b> 笔支出，合计 "
            f"<b style='color: #e74c3c;'>{total:.2f}</b> 元"
        )

        # 填充表格
        self.table.setRowCount(len(expenses))
        for row, exp in enumerate(expenses):
            self.table.setItem(row, 0, QTableWidgetItem(exp.date))
            self.table.setItem(row, 1, QTableWidgetItem(exp.parent_category_name))
            self.table.setItem(row, 2, QTableWidgetItem(exp.category_name))

            amount_item = QTableWidgetItem(f"{exp.amount:.2f}")
            amount_item.setTextAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
            self.table.setItem(row, 3, amount_item)

            note_item = QTableWidgetItem(exp.note if exp.note else "")
            self.table.setItem(row, 4, note_item)

            # 操作按钮
            btn_widget = QWidget()
            btn_layout = QHBoxLayout(btn_widget)
            btn_layout.setContentsMargins(5, 2, 5, 2)
            btn_layout.setSpacing(5)

            edit_btn = QPushButton("✏️")
            edit_btn.setFixedSize(32, 28)
            edit_btn.setToolTip("编辑")
            edit_btn.clicked.connect(lambda checked, eid=exp.id: self.edit_expense(eid))

            delete_btn = QPushButton("🗑️")
            delete_btn.setFixedSize(32, 28)
            delete_btn.setToolTip("删除")
            delete_btn.clicked.connect(lambda checked, eid=exp.id: self.delete_expense(eid))

            btn_layout.addWidget(edit_btn)
            btn_layout.addWidget(delete_btn)
            btn_layout.addStretch()

            self.table.setCellWidget(row, 5, btn_widget)

        # 调整列宽
        self.table.setColumnWidth(0, 110)
        self.table.setColumnWidth(1, 120)
        self.table.setColumnWidth(2, 120)
        self.table.setColumnWidth(3, 100)
        self.table.setColumnWidth(4, 200)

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
                return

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

    def edit_expense(self, expense_id: int):
        """编辑记录"""
        dialog = EditExpenseDialog(self.db, expense_id, self)
        if dialog.exec():
            self.refresh()

    def delete_expense(self, expense_id: int):
        """删除记录"""
        reply = QMessageBox.question(
            self, "确认删除", "确定要删除这条记账记录吗？\n此操作不可撤销。",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.db.delete_expense(expense_id)
            self.refresh()

    def export_csv(self):
        """导出为 CSV 文件"""
        year, month = self.get_selected_month()
        expenses = self.db.get_expenses(year, month)

        if not expenses:
            QMessageBox.information(self, "提示", "当前月份没有数据可导出")
            return

        default_name = f"墨晚记账_{year}_{month:02d}.csv"
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出 CSV", default_name, "CSV 文件 (*.csv)"
        )
        if not file_path:
            return

        try:
            with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["日期", "一级分类", "二级分类", "金额（元）", "备注"])
                for exp in expenses:
                    writer.writerow([
                        exp.date,
                        exp.parent_category_name,
                        exp.category_name,
                        f"{exp.amount:.2f}",
                        exp.note
                    ])
            QMessageBox.information(
                self, "导出成功",
                f"✅ 已导出 {len(expenses)} 条记录到：\n{file_path}"
            )
        except Exception as e:
            QMessageBox.critical(self, "导出失败", f"导出时出错：{str(e)}")
