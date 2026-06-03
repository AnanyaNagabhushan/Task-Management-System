from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLineEdit, QPushButton, QMessageBox
from utils.styles import APP_STYLE, BUTTON_BLUE, LINE_EDIT_STYLE
from PyQt5.QtCore import Qt


class ForgotPasswordWindow(QWidget):
    """
    Window for initiating password reset by entering the email.
    Sends a reset link to the provided email and navigates to reset password screen.
    """

    def __init__(self, api_client, go_to_reset_callback):
        """
        Initialize the forgot password window.

        Args:
            api_client: Instance of APIClient for backend interaction.
            go_to_reset_callback: Function to call to proceed to reset password screen.
        """
        super().__init__()
        self.api_client = api_client
        self.go_to_reset_callback = go_to_reset_callback
        self.init_ui()

    def init_ui(self):
        """
        Set up UI elements including email input and send reset link button.
        """
        self.setWindowTitle("Forgot Password")
        self.setWindowFlags(self.windowFlags() & ~Qt.WindowMaximizeButtonHint)
        self.setGeometry(200, 200, 400, 200)
        self.setStyleSheet(APP_STYLE)

        layout = QVBoxLayout()

        # Email input field
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email")
        self.email_input.setStyleSheet(LINE_EDIT_STYLE)
        layout.addWidget(self.email_input)

        # Send reset link button
        send_btn = QPushButton("Send Reset Link")
        send_btn.setStyleSheet(BUTTON_BLUE)
        send_btn.clicked.connect(self.handle_forgot)
        layout.addWidget(send_btn)

        self.setLayout(layout)

    def handle_forgot(self):
        """
        Handle the forgot password request.
        Validates email input, calls API to send reset link, and navigates to reset password screen on success.
        """
        email = self.email_input.text().strip()
        if not email:
            QMessageBox.warning(self, "Error", "Enter email")
            return

        data, status = self.api_client.forgot_password(email)
        if status == 200:
            QMessageBox.information(self, "Info", "Reset link sent")
            self.go_to_reset_callback(email)
        else:
            QMessageBox.warning(self, "Error", data.get("message", f"Failed ({status})"))
