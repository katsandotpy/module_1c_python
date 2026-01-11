from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QListWidget, QTableWidget, QTableWidgetItem,
    QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt

from app import models


def cast_value(value, pg_type):
    if value == "":
        return None

    try:
        if pg_type in ("integer", "bigint", "smallint"):
            return int(value)
        if pg_type in ("numeric", "double precision", "real"):
            return float(value)
        if pg_type == "boolean":
            return value.lower() in ("true", "1", "yes")
        return value
    except ValueError:
        raise ValueError(f"Неверный тип данных ({pg_type})")


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Katsan ERP")
        self.resize(1200, 650)

        self.current_table = None
        self.pk_column = None
        self.columns = []

        main = QHBoxLayout(self)

        # ===== TABLE LIST =====
        self.table_list = QListWidget()
        self.table_list.addItems(models.get_tables())
        self.table_list.currentTextChanged.connect(self.load_table)
        main.addWidget(self.table_list, 1)

        # ===== RIGHT SIDE =====
        right = QVBoxLayout()
        main.addLayout(right, 4)

        self.table = QTableWidget()
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        right.addWidget(self.table)

        # ===== BUTTONS =====
        buttons = QHBoxLayout()

        self.add_btn = QPushButton("➕ Добавить")
        self.save_btn = QPushButton("💾 Сохранить")
        self.delete_btn = QPushButton("🗑 Удалить")

        self.add_btn.clicked.connect(self.add_row)
        self.save_btn.clicked.connect(self.save_row)
        self.delete_btn.clicked.connect(self.delete_row)

        buttons.addWidget(self.add_btn)
        buttons.addWidget(self.save_btn)
        buttons.addWidget(self.delete_btn)
        buttons.addStretch()

        right.addLayout(buttons)

        if self.table_list.count():
            self.table_list.setCurrentRow(0)

    # ===== LOAD =====
    def load_table(self, table_name):
        self.current_table = table_name
        self.pk_column = models.get_primary_key(table_name)
        self.columns = models.get_columns(table_name)

        data = models.fetch_data(table_name)

        self.table.clear()
        self.table.setRowCount(0)
        self.table.setColumnCount(len(self.columns))
        self.table.setHorizontalHeaderLabels(
            [c["column_name"] for c in self.columns]
        )

        for row in data:
            self._append_row(row)

    def _append_row(self, row_data):
        row = self.table.rowCount()
        self.table.insertRow(row)
        for i, col in enumerate(self.columns):
            value = row_data.get(col["column_name"])
            self.table.setItem(
                row,
                i,
                QTableWidgetItem("" if value is None else str(value))
            )

    # ===== ACTIONS =====
    def add_row(self):
        self.table.insertRow(self.table.rowCount())

    def save_row(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "Ошибка", "Строка не выбрана")
            return

        data = {}
        pk_value = None

        try:
            for i, col in enumerate(self.columns):
                item = self.table.item(row, i)
                text = item.text() if item else ""
                value = cast_value(text, col["data_type"])

                if col["column_name"] == self.pk_column:
                    pk_value = value
                else:
                    data[col["column_name"]] = value

            if pk_value is None:
                # INSERT
                new_pk = models.insert_row(
                    self.current_table,
                    self.pk_column,
                    data
                )

                pk_index = [
                    c["column_name"] for c in self.columns
                ].index(self.pk_column)

                self.table.setItem(
                    row,
                    pk_index,
                    QTableWidgetItem(str(new_pk))
                )
            else:
                # UPDATE
                models.update_row(
                    self.current_table,
                    self.pk_column,
                    pk_value,
                    data
                )

        except Exception as e:
            QMessageBox.critical(self, "Ошибка", str(e))

    def delete_row(self):
        row = self.table.currentRow()
        if row < 0:
            return

        if not self.pk_column:
            QMessageBox.warning(self, "Ошибка", "Нет PRIMARY KEY")
            return

        pk_index = [
            c["column_name"] for c in self.columns
        ].index(self.pk_column)

        item = self.table.item(row, pk_index)
        if not item or not item.text():
            QMessageBox.warning(self, "Ошибка", "Строка не сохранена")
            return

        if QMessageBox.question(
            self,
            "Удаление",
            "Удалить строку?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        ) == QMessageBox.StandardButton.Yes:
            models.delete_row(
                self.current_table,
                self.pk_column,
                item.text()
            )
            self.load_table(self.current_table)
