import sys
from PyQt6.QtWidgets import QApplication
from views import AuthWindow, MainWindow

def main():
    app = QApplication(sys.argv)
    
    auth_window = AuthWindow()
    
    auth_window.login_success.connect(lambda user_id: MainWindow(user_id).show())
    auth_window.register_success.connect(lambda: auth_window.toggle_pages())
    
    auth_window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()