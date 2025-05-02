import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget, QMenuBar,
    QWidget, QStackedWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QLabel, QCheckBox, QSizePolicy,
    QMessageBox, QStyle, QDialog, QComboBox, QFrame, QFormLayout
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon, QAction
from controllers import UserController

def show_error(message):
    QMessageBox.critical(None, "Ошибка", message)

def show_success(message):
    QMessageBox.information(None, "Успех", message)

class MainWindow(QMainWindow):
    def __init__(self, user_id: int):
        super().__init__()
        self.user_id = user_id
        # self.print_user_roles()
        
        self.setWindowTitle("Access Control System")
        self.setGeometry(100, 100, 800, 600)

        # Создаем центральный виджет и макет
        central_widget = QWidget()
        layout = QVBoxLayout(central_widget)

        # Добавляем метку в макет
        label = QLabel("Welcome to the Access Control System")
        layout.addWidget(label)

        self.setCentralWidget(central_widget)

        # Создаем меню
        self.create_menu()

    def create_menu(self):
        # Создаем меню
        menu_bar = self.menuBar()

        # Создаем меню "File"
        file_menu = menu_bar.addMenu("File")

        # Создаем действия для меню "File"
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

    def print_user_roles(self):
        """Получаем и выводим роли пользователя"""
        controller = UserController()
        user, roles = controller.get_user_with_roles(self.user_id)
        print(f"Пользователь: {user.username}")
        print(f"Роли: {', '.join(roles)}")


class AuthWindow(QWidget):
    login_success = pyqtSignal(int)
    register_success = pyqtSignal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Access Control System - Authentication")
        self.setFixedSize(400, 300)
        
        self.init_ui()
        self.setup_password_visibility()
        self.setup_controllers()

    def init_ui(self):
        # Основной контейнер
        self.stacked_widget = QStackedWidget()
        
        # Создаем страницы
        self.login_page = self.create_login_page()
        self.register_page = self.create_register_page()
        
        self.stacked_widget.addWidget(self.login_page)
        self.stacked_widget.addWidget(self.register_page)
        
        # Переключатель страниц
        self.switch_label = QLabel("Нет аккаунта? <a href='#'>Зарегистрироваться</a>")
        self.switch_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.switch_label.linkActivated.connect(self.toggle_pages)
        
        # Основной лейаут
        layout = QVBoxLayout()
        layout.addWidget(self.stacked_widget)
        layout.addWidget(self.switch_label)
        self.setLayout(layout)

    def create_login_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        
        self.login_username = QLineEdit()
        self.login_username.setClearButtonEnabled(True)
        self.login_username.setPlaceholderText("Имя пользователя")
        
        self.login_password = QLineEdit()
        self.login_password.setClearButtonEnabled(True)
        self.login_password.setPlaceholderText("Пароль")
        self.login_password.setEchoMode(QLineEdit.EchoMode.Password)
        
        self.login_btn = QPushButton("Войти")
        self.login_btn.clicked.connect(self.handle_login)
        
        layout.addWidget(QLabel("<h2>Вход в систему</h2>"))
        layout.addWidget(self.login_username)
        layout.addWidget(self.login_password)
        layout.addWidget(self.login_btn)
        
        page.setLayout(layout)
        return page

    def create_register_page(self):
        page = QWidget()
        layout = QVBoxLayout()
        
        self.reg_username = QLineEdit()
        self.reg_username.setClearButtonEnabled(True)
        self.reg_username.setPlaceholderText("Имя пользователя")
        
        self.reg_email = QLineEdit()
        self.reg_email.setClearButtonEnabled(True)
        self.reg_email.setPlaceholderText("Email")
        
        self.reg_password = QLineEdit()
        self.reg_password.setClearButtonEnabled(True)
        self.reg_password.setPlaceholderText("Пароль")
        self.reg_password.setEchoMode(QLineEdit.EchoMode.Password)
        
        self.reg_confirm_password = QLineEdit()
        self.reg_confirm_password.setClearButtonEnabled(True)
        self.reg_confirm_password.setPlaceholderText("Повторите пароль")
        self.reg_confirm_password.setEchoMode(QLineEdit.EchoMode.Password)
        
        self.reg_btn = QPushButton("Зарегистрироваться")
        self.reg_btn.clicked.connect(self.handle_register)
        
        layout.addWidget(QLabel("<h2>Регистрация</h2>"))
        layout.addWidget(self.reg_username)
        layout.addWidget(self.reg_email)
        layout.addWidget(self.reg_password)
        layout.addWidget(self.reg_confirm_password)
        layout.addWidget(self.reg_btn)
        
        page.setLayout(layout)
        return page

    def setup_password_visibility(self):
        # Добавляем иконки "глаз" для полей паролей
        for field in [self.login_password, self.reg_password, self.reg_confirm_password]:
            action = QAction(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton), "Показать пароль", self)
            action.triggered.connect(lambda _, f=field: self.toggle_password_visibility(f))
            field.addAction(action, QLineEdit.ActionPosition.TrailingPosition)

    def toggle_password_visibility(self, field):
        if field.echoMode() == QLineEdit.EchoMode.Password:
            field.setEchoMode(QLineEdit.EchoMode.Normal)
        else:
            field.setEchoMode(QLineEdit.EchoMode.Password)

    def toggle_pages(self):
        current_index = self.stacked_widget.currentIndex()
        new_index = 1 if current_index == 0 else 0
        self.stacked_widget.setCurrentIndex(new_index)
        self.switch_label.setText(
            "Уже есть аккаунт? <a href='#'>Войти</a>" 
            if new_index == 1 
            else "Нет аккаунта? <a href='#'>Зарегистрироваться</a>"
        )

    def setup_controllers(self):
        self.controller = UserController()

    def handle_login(self):
        username = self.login_username.text()
        password = self.login_password.text()
        
        if not username or not password:
            show_error("Все поля обязательны для заполнения!")
            return
        
        user = self.controller.authenticate_user(username, password)
        if user:
            self.controller.add_access_log(user.id, "login_success")
            self.login_success.emit(user.id)
            self.close()
        else:
            self.controller.add_access_log(0, "login_failed")
            show_error("Неверные учетные данные")

    def handle_register(self):
        # Проверка сложности пароля по ГОСТ
        if not self.validate_password(self.reg_password.text()):
            show_error("Пароль не соответствует требованиям ГОСТ Р 53114-2008\n\nНужно хотя бы 1: маленький и большой символы, цифру и знак. А длина пароля должна быть не менее 8 символов")
            return
        
        if self.reg_password.text() != self.reg_confirm_password.text():
            show_error("Пароли не совпадают")
            return
        
        user_data = {
            "username": self.reg_username.text(),
            "email": self.reg_email.text(),
            "password": self.reg_password.text()
        }
        
        result = self.controller.register_user(**user_data)
        if result:
            self.register_success.emit()
            self.toggle_pages()  # Переключаем на страницу входа
            show_success("Регистрация успешна! Теперь выполните вход")
        else:
            show_error("Ошибка регистрации: Пользователь с такой почтой или именем уже найден, меняйте")

    def validate_password(self, password):
        # ГОСТ Р 53114-2008: минимум 8 символов, верхний/нижний регистр, цифры, спецсимволы
        if len(password) < 8:
            return False
        if not any(c.isupper() for c in password):
            return False
        if not any(c.islower() for c in password):
            return False
        if not any(c.isdigit() for c in password):
            return False
        if not any(c in "!@#$%^&*()_+-=[]{}|;:'\",./<>?`~" for c in password):
            return False
        return True