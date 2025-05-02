import sys
from PyQt6.QtWidgets import QApplication
from views import AuthWindow, MainWindow

class AppManager:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.auth_window = AuthWindow()
        self.main_window = None
        
        self.auth_window.login_success.connect(self.show_main_window)
        self.auth_window.show()

    def show_main_window(self, user_id):
        self.auth_window.close()
        self.main_window = MainWindow(user_id)
        self.main_window.show()

    def run(self):
        sys.exit(self.app.exec())

if __name__ == "__main__":
    manager = AppManager()
    manager.run()