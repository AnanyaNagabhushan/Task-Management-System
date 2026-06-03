import sys
from PyQt5.QtWidgets import QApplication
from api_client import APIClient
from windows.welcome import WelcomeWindow
from windows.login import LoginWindow
from windows.register import RegisterWindow
from windows.forgot_password import ForgotPasswordWindow
from windows.reset_password import ResetPasswordWindow
from windows.dashboard import Dashboard


class AppController:
    """
    This class manages the flow of the application, controlling which window is displayed 
    and handling transitions between different screens like login, registration, password 
    reset, and dashboard.
    """

    def __init__(self):
        """
        Initialize the controller with the API client and show the welcome window first.
        """
        self.api_client = APIClient()
        self.current_window = None
        self.show_welcome()

    def _show_window(self, win):
        """
        Helper function to display a new window and close the previous one.
        
        Args:
            win: The window instance to be displayed.
        """
        if self.current_window is not None:
            try:
                self.current_window.close()
            except Exception:
                pass
        self.current_window = win
        self.current_window.show()

    def show_welcome(self):
        """
        Display the welcome window with options to go to login or registration.
        """
        welcome_win = WelcomeWindow(
            api_client=self.api_client,
            go_to_login_callback=self.show_login,
            go_to_register_callback=self.show_register,
        )
        self._show_window(welcome_win)

    def show_login(self):
        """
        Display the login window with options to go to register, forgot password, 
        or dashboard after successful login.
        """
        login_win = LoginWindow(
            api_client=self.api_client,
            go_to_register_callback=self.show_register,
            go_to_forgot_callback=self.show_forgot,
            go_to_dashboard_callback=self.show_dashboard,
        )
        self._show_window(login_win)

    def show_register(self):
        """
        Display the registration window with an option to go back to login.
        """
        register_win = RegisterWindow(
            api_client=self.api_client,
            go_to_login_callback=self.show_login,
        )
        self._show_window(register_win)

    def show_forgot(self):
        """
        Display the forgot password window with an option to proceed to reset password.
        """
        forgot_win = ForgotPasswordWindow(
            api_client=self.api_client,
            go_to_reset_callback=self.show_reset_password,
        )
        self._show_window(forgot_win)

    def show_reset_password(self, email):
        """
        Display the reset password window for a given email with an option to go back to login.

        Args:
            email: The email address for which the password needs to be reset.
        """
        reset_win = ResetPasswordWindow(
            api_client=self.api_client,
            email=email,
            go_to_login_callback=self.show_login,
        )
        self._show_window(reset_win)

    def show_dashboard(self, username="User"):
        """
        Display the dashboard window for the given username. Allows returning back to welcome.

        Args:
            username: The name of the logged-in user, default is "User".
        """
        dashboard_win = Dashboard(
            api_client=self.api_client,
            username=username,
        )
        dashboard_win.back_to_welcome.connect(self.show_welcome)
        self._show_window(dashboard_win)


if __name__ == "__main__":
    """
    Entry point of the application. Initializes the Qt application and starts the controller.
    """
    app = QApplication(sys.argv)
    controller = AppController()
    sys.exit(app.exec_())
