from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QPushButton, QMessageBox, QHBoxLayout
from utils.styles import APP_STYLE, BUTTON_BLUE, LINE_EDIT_STYLE
from .register import valid_password  # reuse the validation
from PyQt5.QtCore import Qt


class ResetPasswordWindow(QWidget):
    """
    Window for resetting the user's password. 
    Includes new password, confirm password, and toggle visibility functionality.
    """

    def __init__(self, api_client, email, go_to_login_callback):
        """
        Initialize the reset password window.

        Args:
            api_client: Instance of APIClient for backend interaction.
            email: The email address for which the password will be reset.
            go_to_login_callback: Function to call after successful password reset.
        """
        super().__init__()
        self.api_client = api_client
        self.email = email
        self.go_to_login_callback = go_to_login_callback
        self.init_ui()

    def init_ui(self):
        """
        Set up the UI elements including input fields, toggle eye button, and reset button.
        """
        self.setWindowTitle("Reset Password")
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowMaximizeButtonHint)
        self.setGeometry(200, 200, 400, 250)
        self.setStyleSheet(APP_STYLE)

        layout = QVBoxLayout()

        # New password input with toggle visibility button
        pwd_layout = QHBoxLayout()
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("New Password")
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

        # Reset password button
        reset_btn = QPushButton("Reset Password")
        reset_btn.setStyleSheet(BUTTON_BLUE)
        reset_btn.clicked.connect(self.handle_reset)
        layout.addWidget(reset_btn)

        self.setLayout(layout)

    def handle_reset(self):
        """
        Handle the password reset process.
        Validates inputs, checks password rules, confirms action, and calls API to reset.
        """
        new_password = self.password_input.text().strip()
        confirm_pwd = self.confirm_password_input.text().strip()

        if not new_password or not confirm_pwd:
            QMessageBox.warning(self, "Error", "Fill all password fields")
            return
        if new_password != confirm_pwd:
            QMessageBox.warning(self, "Error", "Passwords do not match")
            return
        if not valid_password(new_password):
            QMessageBox.warning(self, "Error", "Password must be ≥6 chars and include a number")
            return

        confirm = QMessageBox.question(
            self, "Confirm Reset", "Are you sure you want to reset your password?",
            QMessageBox.Yes | QMessageBox.No
        )
        if confirm == QMessageBox.Yes:
            data, status = self.api_client.reset_password(self.email, new_password)
            if status == 200:
                QMessageBox.information(self, "Success", "Password reset successful!")
                self.go_to_login_callback()
            else:
                QMessageBox.warning(self, "Error", data.get("message", f"Reset failed ({status})"))
