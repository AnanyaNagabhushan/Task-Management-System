from PyQt5.QtWidgets import QWidget, QVBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox

class VerifyCodeWindow(QWidget):
    """
    Window for entering and verifying the code sent to the user's email.
    Allows moving to reset password if verification is successful.
    """

    def __init__(self, api_client, email, go_to_reset_callback=None):
        """
        Initialize the verification code window.

        Args:
            api_client: Instance of APIClient to interact with backend.
            email: Email address where the verification code was sent.
            go_to_reset_callback: Function to call to proceed to reset password.
        """
        super().__init__()
        self.api_client = api_client
        self.email = email
        self.go_to_reset_callback = go_to_reset_callback
        self.setWindowTitle("Verify Code")
        self.setGeometry(300, 200, 400, 250)

        layout = QVBoxLayout()
        layout.addWidget(QLabel(f"Enter verification code sent to {email}:"))

        # Input field for the verification code
        self.code_input = QLineEdit()
        self.code_input.setPlaceholderText("Code")
        layout.addWidget(self.code_input)

        # Verify button
        btn_verify = QPushButton("Verify")
        btn_verify.setStyleSheet("background: blue; color: white;")
        btn_verify.clicked.connect(self.handle_verify)
        layout.addWidget(btn_verify)

        self.setLayout(layout)

    def handle_verify(self):
        """
        Handle the verification of the entered code.
        Shows a message box with success or error and calls reset password callback if successful.
        """
        code = self.code_input.text().strip()
        if not code:
            QMessageBox.warning(self, "Error", "Enter the code.")
            return

        data, status = self.api_client.verify_code(code)
        if status == 200:
            QMessageBox.information(self, "Success", "Code verified! Set a new password.")
            if self.go_to_reset_callback:
                self.go_to_reset_callback(self.email)
        else:
            QMessageBox.warning(self, "Error", data.get("message", "Invalid code"))
