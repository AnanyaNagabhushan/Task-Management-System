from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QPushButton, QMessageBox, QHBoxLayout
from utils.styles import APP_STYLE, BUTTON_BLUE, LINE_EDIT_STYLE
from PyQt5.QtCore import Qt


class LoginWindow(QWidget):
    """
    Window for user login. Provides fields for email and password,
    password visibility toggle, and navigation to register or forgot password screens.
    """

    def __init__(self, api_client, go_to_register_callback, go_to_forgot_callback, go_to_dashboard_callback):
        """
        Initialize the login window.

        Args:
            api_client: Instance of APIClient for backend interaction.
            go_to_register_callback: Function to call to navigate to registration screen.
            go_to_forgot_callback: Function to call to navigate to forgot password screen.
            go_to_dashboard_callback: Function to call to navigate to dashboard after successful login.
        """
        super().__init__()
        self.api_client = api_client
        self.go_to_register_callback = go_to_register_callback
        self.go_to_forgot_callback = go_to_forgot_callback
        self.go_to_dashboard_callback = go_to_dashboard_callback
        self.init_ui()

    def init_ui(self):
        """
        Set up UI elements including email and password inputs,
        toggle button for password visibility, and navigation buttons.
        """
        self.setWindowTitle("Login")
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowMaximizeButtonHint)
        self.setGeometry(200, 200, 400, 300)
        self.setStyleSheet(APP_STYLE)

        layout = QVBoxLayout()

        # Email input
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email")
        self.email_input.setStyleSheet(LINE_EDIT_STYLE)
        layout.addWidget(self.email_input)

        # Password input with toggle visibility
        pwd_layout = QHBoxLayout()
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setStyleSheet(LINE_EDIT_STYLE)
        pwd_layout.addWidget(self.password_input)

        toggle_btn = QPushButton("👁")
        toggle_btn.setCheckable(True)
        toggle_btn.setStyleSheet(BUTTON_BLUE)
        toggle_btn.clicked.connect(
            lambda: self.password_input.setEchoMode(
                QLineEdit.Normal if toggle_btn.isChecked() else QLineEdit.Password
            )
        )
        pwd_layout.addWidget(toggle_btn)
        layout.addLayout(pwd_layout)

        # Login button
        login_btn = QPushButton("Login")
        login_btn.setStyleSheet(BUTTON_BLUE)
        login_btn.clicked.connect(self.handle_login)
        layout.addWidget(login_btn)

        # Register button
        register_btn = QPushButton("Register")
        register_btn.setStyleSheet(BUTTON_BLUE)
        register_btn.clicked.connect(self.go_to_register_callback)
        layout.addWidget(register_btn)

        # Forgot password button
        forgot_btn = QPushButton("Forgot Password")
        forgot_btn.setStyleSheet(BUTTON_BLUE)
        forgot_btn.clicked.connect(self.go_to_forgot_callback)
        layout.addWidget(forgot_btn)

        self.setLayout(layout)

    def handle_login(self):
        """
        Handle the login process. Validates input, calls API to login,
        and navigates to dashboard if successful.
        Shows message boxes for errors or success.
        """
        email = self.email_input.text().strip()
        password = self.password_input.text().strip()

        if not email or not password:
            QMessageBox.warning(self, "Error", "Enter email and password")
            return

        data, status = self.api_client.login(email, password)
        if status == 200 and "access_token" in data:
            self.api_client.set_token(data["access_token"])
            username = email.split("@")[0]  # fallback
            QMessageBox.information(self, "Success", "Login successful!")
            self.go_to_dashboard_callback(username)
        else:
            QMessageBox.warning(self, "Error", data.get("message", "Incorrect email or password"))
