from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton
from PyQt5.QtCore import Qt
from utils.styles import APP_STYLE, BUTTON_BLUE, HEADER_LABEL


class WelcomeWindow(QWidget):
    """
    The first screen of the application. Provides options to log in or register.
    """

    def __init__(self, api_client, go_to_login_callback, go_to_register_callback):
        """
        Initialize the welcome window.

        Args:
            api_client: Instance of APIClient for backend interactions.
            go_to_login_callback: Function to call when login button is clicked.
            go_to_register_callback: Function to call when register button is clicked.
        """
        super().__init__()
        self.api_client = api_client
        self.go_to_login_callback = go_to_login_callback
        self.go_to_register_callback = go_to_register_callback
        self.init_ui()

    def init_ui(self):
        """
        Set up the UI elements of the welcome window, including labels and buttons.
        """
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowMaximizeButtonHint)
        self.setWindowTitle("Welcome")
        self.setGeometry(200, 200, 400, 200)
        self.setStyleSheet(APP_STYLE)

        layout = QVBoxLayout()

        # Header label
        label = QLabel("Welcome to Task Manager")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet(HEADER_LABEL)
        layout.addWidget(label)

        # Login button
        login_btn = QPushButton("Login")
        login_btn.setStyleSheet(BUTTON_BLUE)
        login_btn.clicked.connect(self.go_to_login_callback)
        layout.addWidget(login_btn)

        # Register button
        register_btn = QPushButton("Register")
        register_btn.setStyleSheet(BUTTON_BLUE)
        register_btn.clicked.connect(self.go_to_register_callback)
        layout.addWidget(register_btn)

        self.setLayout(layout)
