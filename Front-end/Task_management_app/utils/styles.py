APP_STYLE = """
    QWidget {
        background-color: #f9f9f9;
        font-family: Arial;
        font-size: 11pt;
    }
"""

BUTTON_BLUE = """
    QPushButton {
        background-color: #007BFF;
        color: white;
        font-weight: bold;
        border-radius: 6px;
        padding: 6px 12px;
    }
    QPushButton:hover {
        background-color: #0056b3;
    }
    QPushButton:pressed {
        background-color: #003d80;
    }
"""

LINE_EDIT_STYLE = """
    QLineEdit {
        padding: 6px;
        border: 1px solid #ccc;
        border-radius: 4px;
        font-size: 10pt;
    }
    QLineEdit:focus {
        border: 1px solid #007BFF;
    }
"""

HEADER_LABEL = """
    QLabel {
        font-size: 16pt;
        font-weight: bold;
        color: #007BFF;
    }
"""

TABLE_STYLE = """
    QTableWidget {
        gridline-color: #ccc;
        font-size: 10pt;
        background-color: #ffffff;
    }
    QHeaderView::section {
        background-color: #007BFF;
        color: white;
        font-weight: bold;
        padding: 4px;
        border: none;
    }
    QTableWidget::item:selected {
        background-color: #cce5ff;
    }
    QTableWidget::item {
        padding: 4px;
    }
"""
