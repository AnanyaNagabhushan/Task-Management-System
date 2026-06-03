from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
    QInputDialog, QDialog, QFormLayout, QLineEdit, QDateEdit, QFileDialog, QMenu
)
from PyQt5.QtCore import Qt, pyqtSignal, QDate
from PyQt5.QtGui import QColor, QFont
from datetime import datetime
from utils.styles import BUTTON_BLUE, TABLE_STYLE, HEADER_LABEL


class AddItemDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Add Item")
        self.setFixedSize(300, 150)
        layout = QFormLayout()

        self.content_input = QLineEdit()
        layout.addRow("Content:", self.content_input)

        self.due_input = QDateEdit(calendarPopup=True)
        self.due_input.setDate(QDate.currentDate())
        self.due_input.setDisplayFormat("yyyy-MM-dd")
        self.due_input.setMinimumDate(QDate.currentDate())
        layout.addRow("Due Date:", self.due_input)

        btn = QPushButton("Add")
        btn.setStyleSheet(BUTTON_BLUE)
        btn.clicked.connect(self.accept)
        layout.addWidget(btn)

        self.setLayout(layout)

    def get_data(self):
        return self.content_input.text().strip(), self.due_input.date().toString("yyyy-MM-dd")


class Dashboard(QWidget):
    back_to_welcome = pyqtSignal()

    def __init__(self, api_client, username):
        super().__init__()
        self.api_client = api_client
        self.username = username
        self.current_todo_id = None
        self.init_ui()
        self.load_todos()
        self.todo_table.setWordWrap(True)

    def init_ui(self):
        main_layout = QVBoxLayout()

        # --- Header ---
        header_layout = QHBoxLayout()
        header = QLabel(f"Welcome {self.username}!")
        header.setStyleSheet(HEADER_LABEL)
        header_layout.addWidget(header)

        back_btn = QPushButton("← Logout")
        back_btn.setStyleSheet(BUTTON_BLUE)
        back_btn.clicked.connect(self.logout)
        header_layout.addWidget(back_btn, alignment=Qt.AlignRight)
        main_layout.addLayout(header_layout)

        # --- Main content ---
        content_layout = QHBoxLayout()

        # Todos table
        self.todo_table = QTableWidget()
        self.todo_table.setColumnCount(3)
        self.todo_table.setHorizontalHeaderLabels(["ID", "Title", "Description"])
        self.todo_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.todo_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.todo_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.todo_table.setWordWrap(True)
        self.todo_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.todo_table.setSelectionMode(QTableWidget.MultiSelection)
        self.todo_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.todo_table.setStyleSheet(TABLE_STYLE)
        self.todo_table.itemSelectionChanged.connect(self.on_todo_select)
        self.todo_table.horizontalHeader().setStretchLastSection(True)
        self.todo_table.verticalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        content_layout.addWidget(self.todo_table, 2)

        # Items table
        self.item_table = QTableWidget()
        self.item_table.setColumnCount(5)
        self.item_table.setHorizontalHeaderLabels(["ID", "Content", "Due Date", "Status", "Todo ID"])
        self.item_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.item_table.setWordWrap(True)
        self.item_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.item_table.setSelectionMode(QTableWidget.MultiSelection)
        self.item_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.item_table.setStyleSheet(TABLE_STYLE)
        content_layout.addWidget(self.item_table, 3)

        main_layout.addLayout(content_layout)

        # --- Action buttons ---
        btn_layout = QHBoxLayout()
        buttons = [
            ("Add Todo", self.add_todo),
            ("Update Selected Todo", self.update_selected_todo),
            ("Delete Selected Todos", self.delete_selected_todos),
            ("Add Item", self.add_item),
            ("Delete Selected Items", self.delete_selected_items),
            ("Update Selected Items Status", self.bulk_update_items_status),
            ("Show Overdue (This Todo)", self.show_overdue_current),
            ("Show Overdue (All Todos)", self.show_overdue_all),
            ("Reset View", self.reset_view),
        ]
        for text, func in buttons:
            b = QPushButton(text)
            b.setStyleSheet(BUTTON_BLUE)
            b.clicked.connect(func)
            btn_layout.addWidget(b)

        # Export dropdown
        export_btn = QPushButton("Export ▼")
        export_btn.setStyleSheet("background-color: red; color: white; font-weight: bold; padding: 6px;")
        menu = QMenu()
        menu.addAction("Export Selected Todo", self.export_selected_todo)
        menu.addAction("Export All Todos", self.export_all_todos)
        export_btn.setMenu(menu)
        btn_layout.addWidget(export_btn)

        main_layout.addLayout(btn_layout)
        self.setLayout(main_layout)

    # ----------------- Logout -----------------
    def logout(self):
        try:
            self.api_client.logout()
        except Exception as e:
            print(f"Logout failed: {e}")
        self.api_client.set_token(None)
        self.back_to_welcome.emit()

    # ----------------- TODOS -----------------
    def load_todos(self):
        self.todo_table.setRowCount(0)
        try:
            data, status = self.api_client.get_todos()
            if status != 200:
                QMessageBox.warning(self, "Error", f"Failed to fetch todos: {data}")
                return

            todos = data if isinstance(data, list) else data.get("todos", [])

            for row, t in enumerate(todos):
                self.todo_table.insertRow(row)

                # ID
                self.todo_table.setItem(row, 0, QTableWidgetItem(str(t["id"])))

                # Title
                self.todo_table.setItem(row, 1, QTableWidgetItem(t["title"]))

                # Description (fix NoneType)
                desc_text = t.get("description") or ""
                desc_item = QTableWidgetItem(desc_text)
                desc_item.setFont(QFont("Arial", 10))
                desc_item.setTextAlignment(Qt.AlignLeft | Qt.AlignTop)
                desc_item.setToolTip(desc_text)
                desc_item.setFlags(Qt.ItemIsEnabled | Qt.ItemIsSelectable)
                self.todo_table.setItem(row, 2, desc_item)

                # Adjust row height
                char_per_line = 60
                line_count = desc_text.count('\n') + max(len(desc_text) // char_per_line, 0) + 1
                self.todo_table.setRowHeight(row, line_count * 20)

            # Adjust column widths
            self.todo_table.setColumnWidth(0, 50)
            self.todo_table.setColumnWidth(1, 150)
            self.todo_table.setColumnWidth(2, 600)

        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    # ----------------- TODOS ACTIONS -----------------
    def add_todo(self):
        title, ok = QInputDialog.getText(self, "Add Todo", "Enter title:")
        if not ok or not title.strip():
            return
        desc, _ = QInputDialog.getMultiLineText(self, "Add Todo", "Enter description (optional):")
        self.api_client.create_todo(title, desc)
        self.load_todos()

    def update_selected_todo(self):
        selected = self.todo_table.selectionModel().selectedRows()
        if not selected or len(selected) > 1:
            QMessageBox.information(self, "Info", "Select exactly one todo to update.")
            return
        row = selected[0].row()
        todo_id = int(self.todo_table.item(row, 0).text())
        current_title = self.todo_table.item(row, 1).text()
        current_desc = self.todo_table.item(row, 2).text()

        new_title, ok = QInputDialog.getText(self, "Update Todo", "Enter new title:", text=current_title)
        if not ok or not new_title.strip():
            return
        new_desc, ok = QInputDialog.getMultiLineText(self, "Update Todo", "Enter new description:", text=current_desc)
        if not ok:
            return
        self.api_client.update_todo(todo_id, title=new_title, description=new_desc)
        self.load_todos()

    def delete_selected_todos(self):
        selected = self.todo_table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.information(self, "Info", "No todos selected.")
            return
        confirm = QMessageBox.question(self, "Confirm", "Delete selected todos?")
        if confirm != QMessageBox.Yes:
            return
        todo_ids = [int(self.todo_table.item(r.row(), 0).text()) for r in selected]
        for tid in todo_ids:
            self.api_client.delete_todo(tid)
        self.load_todos()
        self.item_table.setRowCount(0)

    # ----------------- ITEMS -----------------
    def on_todo_select(self):
        selected = self.todo_table.selectionModel().selectedRows()
        if not selected:
            self.current_todo_id = None
            self.item_table.setRowCount(0)
            return
        self.current_todo_id = int(self.todo_table.item(selected[0].row(), 0).text())
        self.load_items(self.current_todo_id)

    def load_items(self, todo_id):
        self.item_table.setRowCount(0)
        try:
            data, status = self.api_client.get_items(todo_id)
            if status != 200:
                QMessageBox.warning(self, "Error", f"Failed to fetch items: {data}")
                return
            items = data if isinstance(data, list) else data.get("items", [])
            for row, it in enumerate(items):
                self.item_table.insertRow(row)
                self.item_table.setItem(row, 0, QTableWidgetItem(str(it["id"])))
                self.item_table.setItem(row, 1, QTableWidgetItem(it["content"]))

                due_date = it.get("due_date", "")
                due_item = QTableWidgetItem(due_date)
                if due_date:
                    due_dt = datetime.strptime(due_date, "%Y-%m-%d").date()
                    if due_dt < datetime.today().date() and it.get("status") != "Completed":
                        due_item.setForeground(QColor("red"))
                self.item_table.setItem(row, 2, due_item)
                self.item_table.setItem(row, 3, QTableWidgetItem(it.get("status", "")))
                self.item_table.setItem(row, 4, QTableWidgetItem(str(it["todo_id"])))
                self.item_table.setRowHeight(row, 40)
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    # ----------------- ITEMS ACTIONS -----------------
    def add_item(self):
        if not self.current_todo_id:
            QMessageBox.information(self, "Info", "Select a todo first.")
            return
        dialog = AddItemDialog()
        if dialog.exec_() == QDialog.Accepted:
            content, due = dialog.get_data()
            if not content:
                QMessageBox.warning(self, "Error", "Content cannot be empty")
                return
            try:
                self.api_client.create_item(self.current_todo_id, content, due)
                self.load_items(self.current_todo_id)
            except Exception as e:
                QMessageBox.warning(self, "Error", str(e))

    def delete_selected_items(self):
        selected = self.item_table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.information(self, "Info", "No items selected.")
            return
        confirm = QMessageBox.question(self, "Confirm", "Delete selected items?")
        if confirm != QMessageBox.Yes:
            return
        item_ids = [int(self.item_table.item(r.row(), 0).text()) for r in selected]
        try:
            self.api_client.bulk_update_items(item_ids, "delete")
            if self.current_todo_id:
                self.load_items(self.current_todo_id)
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def bulk_update_items_status(self):
        selected = self.item_table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.information(self, "Info", "No items selected.")
            return
        statuses = ["Not Started", "Partially Completed", "Completed"]
        new_status, ok = QInputDialog.getItem(self, "Update Status", "Choose new status:", statuses, 0, False)
        if not ok:
            return
        item_ids = [int(self.item_table.item(r.row(), 0).text()) for r in selected]
        try:
            self.api_client.bulk_update_items(item_ids, new_status)
            if self.current_todo_id:
                self.load_items(self.current_todo_id)
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    # ----------------- EXPORT -----------------
    def export_selected_todo(self):
        selected = self.todo_table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.information(self, "Info", "Select a todo to export.")
            return
        todo_id = int(self.todo_table.item(selected[0].row(), 0).text())
        data, status = self.api_client.get_todos()
        if status != 200:
            QMessageBox.warning(self, "Error", f"Cannot fetch todos: {data}")
            return
        todo = next((t for t in data if t["id"] == todo_id), None)
        if not todo:
            QMessageBox.warning(self, "Error", "Todo not found.")
            return
        items_data, _ = self.api_client.get_items(todo_id)
        items = items_data if isinstance(items_data, list) else items_data.get("items", [])
        filename, _ = QFileDialog.getSaveFileName(self, "Export Todo", f"{todo['title']}.txt", "Text Files (*.txt)")
        if filename:
            with open(filename, "w") as f:
                f.write(f"Todo: {todo['title']}\nDescription: {todo.get('description', '')}\n\nItems:\n")
                for it in items:
                    f.write(f"- {it['content']} | Due: {it.get('due_date','')} | Status: {it.get('status','')}\n")
            QMessageBox.information(self, "Exported", f"Todo exported to {filename}")

    def export_all_todos(self):
        data, status = self.api_client.get_todos()
        if status != 200:
            QMessageBox.warning(self, "Error", f"Cannot fetch todos: {data}")
            return
        filename, _ = QFileDialog.getSaveFileName(self, "Export All Todos", "all_todos.txt", "Text Files (*.txt)")
        if filename:
            with open(filename, "w") as f:
                for t in data:
                    f.write(f"Todo: {t['title']}\nDescription: {t.get('description','')}\nItems:\n")
                    items_data, _ = self.api_client.get_items(t["id"])
                    items = items_data if isinstance(items_data, list) else items_data.get("items", [])
                    for it in items:
                        f.write(f"- {it['content']} | Due: {it.get('due_date','')} | Status: {it.get('status','')}\n")
                    f.write("\n")
            QMessageBox.information(self, "Exported", f"All todos exported to {filename}")

    # ----------------- OVERDUE FILTER -----------------
    def show_overdue_current(self):
        if not self.current_todo_id:
            QMessageBox.information(self, "Info", "Select a todo first.")
            return
        self.item_table.setRowCount(0)
        data, status = self.api_client.get_items(self.current_todo_id)
        items = data if isinstance(data, list) else data.get("items", [])
        overdue_items = [it for it in items if it.get("due_date") and datetime.strptime(it["due_date"], "%Y-%m-%d").date() < datetime.today().date() and it.get("status") != "Completed"]
        for row, it in enumerate(overdue_items):
            self.item_table.insertRow(row)
            self.item_table.setItem(row, 0, QTableWidgetItem(str(it["id"])))
            self.item_table.setItem(row, 1, QTableWidgetItem(it["content"]))
            due_item = QTableWidgetItem(it.get("due_date",""))
            due_item.setForeground(QColor("red"))
            self.item_table.setItem(row, 2, due_item)
            self.item_table.setItem(row, 3, QTableWidgetItem(it.get("status","")))
            self.item_table.setItem(row, 4, QTableWidgetItem(str(it["todo_id"])))
            self.item_table.setRowHeight(row, 40)

    def show_overdue_all(self):
        self.item_table.setRowCount(0)
        todos_data, status = self.api_client.get_todos()
        if status != 200:
            QMessageBox.warning(self, "Error", f"Cannot fetch todos: {todos_data}")
            return
        todos = todos_data if isinstance(todos_data, list) else todos_data.get("todos", [])
        row = 0
        for t in todos:
            items_data, _ = self.api_client.get_items(t["id"])
            items = items_data if isinstance(items_data, list) else items_data.get("items", [])
            for it in items:
                if it.get("due_date") and datetime.strptime(it["due_date"], "%Y-%m-%d").date() < datetime.today().date() and it.get("status") != "Completed":
                    self.item_table.insertRow(row)
                    self.item_table.setItem(row, 0, QTableWidgetItem(str(it["id"])))
                    self.item_table.setItem(row, 1, QTableWidgetItem(it["content"]))
                    due_item = QTableWidgetItem(it["due_date"])
                    due_item.setForeground(QColor("red"))
                    self.item_table.setItem(row, 2, due_item)
                    self.item_table.setItem(row, 3, QTableWidgetItem(it.get("status","")))
                    self.item_table.setItem(row, 4, QTableWidgetItem(str(it["todo_id"])))
                    self.item_table.setRowHeight(row, 40)
                    row += 1

    # ----------------- RESET VIEW -----------------
    def reset_view(self):
        self.load_todos()
        if self.current_todo_id:
            self.load_items(self.current_todo_id)
        else:
            self.item_table.setRowCount(0)
