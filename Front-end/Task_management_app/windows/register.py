import re
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QPushButton, QMessageBox, QHBoxLayout
from utils.styles import APP_STYLE, BUTTON_BLUE, LINE_EDIT_STYLE
from PyQt5.QtCore import Qt


def valid_email(email):
    """
    Check if the email is in a valid format.

    Args:
        email: Email string to validate.

    Returns:
        Match object if valid, None otherwise.
    """
    return re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.(com|co\.in|org|net)$", email)


def valid_password(password):
    """
    Check if the password is at least 6 characters long and contains a number.

    Args:
        password: Password string to validate.

    Returns:
        True if valid, False otherwise.
    """
    return len(password) >= 6 and any(ch.isdigit() for ch in password)


class RegisterWindow(QWidget):
    """
    Window for user registration with fields for username, email, password,
    confirm password, and validations.
    """

    def __init__(self, api_client, go_to_login_callback):
        """
        Initialize the registration window.

        Args:
            api_client: Instance of APIClient for backend interaction.
            go_to_login_callback: Function to call to return to login window.
        """
        super().__init__()
        self.api_client = api_client
        self.go_to_login_callback = go_to_login_callback
        self.init_ui()

    def init_ui(self):
        """
        Set up UI elements including username, email, password, confirm password,
        toggle button for password visibility, and buttons for registration and back to login.
        """
        self.setWindowTitle("Register")
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowMaximizeButtonHint)
        self.setGeometry(200, 200, 400, 350)
        self.setStyleSheet(APP_STYLE)

        layout = QVBoxLayout()

        # Username input
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Username")
        self.username_input.setStyleSheet(LINE_EDIT_STYLE)
        layout.addWidget(self.username_input)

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

        # Confirm password input
        self.confirm_password_input = QLineEdit()
        self.confirm_password_input.setPlaceholderText("Confirm Password")
        self.confirm_password_input.setEchoMode(QLineEdit.Password)
        self.confirm_password_input.setStyleSheet(LINE_EDIT_STYLE)
        layout.addWidget(self.confirm_password_input)

        # Register button
        register_btn = QPushButton("Register")
        register_btn.setStyleSheet(BUTTON_BLUE)
        register_btn.clicked.connect(self.handle_register)
        layout.addWidget(register_btn)

        # Back to login button
        login_btn = QPushButton("Back to Login")
        login_btn.setStyleSheet(BUTTON_BLUE)
        login_btn.clicked.connect(self.go_to_login_callback)
        layout.addWidget(login_btn)

        self.setLayout(layout)

    def handle_register(self):
        """
        Handle the registration process.
        Validates all fields, email format, password rules, and checks if passwords match.
        Calls API to register user and shows messages based on success or failure.
        """
        username = self.username_input.text().strip()
        email = self.email_input.text().strip()
        password = self.password_input.text().strip()
        confirm_pwd = self.confirm_password_input.text().strip()

        if not username or not email or not password or not confirm_pwd:
            QMessageBox.warning(self, "Error", "Fill all fields")
            return
        if not valid_email(email):
            QMessageBox.warning(self, "Error", "Enter a valid email")
            return
        if not valid_password(password):
            QMessageBox.warning(self, "Error", "Password must be ≥6 chars and include a number")
            return
        if password != confirm_pwd:
            QMessageBox.warning(self, "Error", "Passwords do not match")
            return

        data, status = self.api_client.register(username, email, password)
        if status == 201:
            QMessageBox.information(self, "Success", "Registered successfully!")
            self.go_to_login_callback()
        else:
            QMessageBox.warning(self, "Error", data.get("message", f"Registration failed ({status})"))
