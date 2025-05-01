import sys
from PyQt6.QtWidgets import QApplication
from views import AuthWindow, MainWindow

def main():
    app = QApplication(sys.argv)
    
    auth_window = AuthWindow()
    main_window = MainWindow()
    
    auth_window.login_success.connect(main_window.show)
    auth_window.register_success.connect(lambda: auth_window.toggle_pages())
    
    auth_window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()