import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget, QMenuBar,
    QWidget, QStackedWidget, QVBoxLayout, QHBoxLayout,
    QLineEdit, QPushButton, QLabel, QCheckBox, QSizePolicy,
    QMessageBox, QStyle, QDialog, QComboBox, QFrame, QFormLayout, QGroupBox, QListWidget, QDialogButtonBox, QFileDialog, QInputDialog
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from PyQt6.QtGui import QIcon, QAction
from controllers import UserController, AccessController, ObjectController
from models import SessionLocal, AccessLog, SubObject
from pydantic import ValidationError
from schemas import LoginFormData, RegisterFormData, UserData, SubObjectData
import datetime
from icecream import ic
from functools import partial

import qrcode

def show_error(message, parent = None, title: str = "Ошибка"):
    QMessageBox.critical(parent, title, message)

def show_success(message, parent = None, title: str = "Успех"):
    QMessageBox.information(parent, title, message)

def toggle_password_visibility(field):
    if field.echoMode() == QLineEdit.EchoMode.Password:
        field.setEchoMode(QLineEdit.EchoMode.Normal)
    else:
        field.setEchoMode(QLineEdit.EchoMode.Password)

class MainWindow(QMainWindow):
    def __init__(self, user_id = "asdsdasd"):
        super().__init__()
        
        try:
            self.user_model = UserData(user_id=user_id)
        except ValidationError as e:
            return self.show_main_validation_errors(e)
        self.user_id = self.user_model.user_id
        self.selected_object = None
        self.selected_subobject = None

        self.setWindowTitle("Access Control System")
        self.setGeometry(100, 100, 800, 600)

        # Создаем меню
        self.init_ui()
        self.create_menu()
        self.load_objects()
        self.update_ui_state()

        self.is_admin = self.check_user_roles()
        self.init_alarm_ui()

        self.timers = {}
        self.load_open_subobjects()

    def load_open_subobjects(self):
        session = SessionLocal()
        open_subs = session.query(SubObject).filter(
            SubObject.is_open == True,
            SubObject.open_until > datetime.datetime.now()
        ).all()
        
        for sub in open_subs:
            self.start_auto_close_timer(sub.id, sub.auto_close_time)
        for sub in open_subs:
            try:
                sub_model = SubObjectModel(
                    id=sub.id,
                    is_open=sub.is_open,
                    open_until=sub.open_until,
                    auto_close_time=sub.auto_close_time,
                    name=sub.name,
                    current_attempts=sub.current_attempts,
                    max_attempts=sub.max_attempts,
                    alarm=sub.alarm
                )
                self.start_auto_close_timer(sub_model.id, sub_model.auto_close_time)
            except ValidationError as e:
                self.show_main_validation_errors(e)

    def start_auto_close_timer(self, sub_id, delay):
        timer = QTimer()
        timer.setSingleShot(True)  # БЕЗ НЕГО Таймер будет срабатывать бесконечно через заданный интервал, вызывая reactivate_access каждые N миллисекунд
        timer.timeout.connect(lambda: self.close_subobject(sub_id))
        timer.start(delay * 1000)
        self.timers[sub_id] = timer

    def close_subobject(self, sub_id):
        session = SessionLocal()
        sub = session.query(SubObject).get(sub_id)
        sub.is_open = False
        session.commit()
        self.timers.pop(sub_id, None)
        self.reactivate_access(sub)

    def init_ui(self):
        # Создаем центральный виджет и макет
        central_widget = QWidget()
        layout = QVBoxLayout(central_widget)

        # Добавляем метку в макет
        # label = QLabel("Welcome to the Access Control System")
        # layout.addWidget(label)

        self.setCentralWidget(central_widget)
        
        # Панель выбора объектов
        self.object_btn = QPushButton("Выбрать объект")
        self.object_btn.clicked.connect(self.select_object)
        
        self.subobject_btn = QPushButton("Выбрать подобъект")
        self.subobject_btn.clicked.connect(self.select_subobject)
        self.subobject_btn.setEnabled(False)
        
        # Фрейм тестирования
        self.test_frame = QGroupBox("Тестирование доступа")
        self.init_test_frame()
        
        layout.addWidget(self.object_btn)
        layout.addWidget(self.subobject_btn)
        layout.addWidget(self.test_frame)

    def init_test_frame(self):
        layout = QFormLayout()

        hbox = QHBoxLayout()
        button1 = QPushButton("Пароль")
        button2 = QPushButton("Голос")
        button3 = QPushButton("QR-код")
        # button4 = QPushButton("Код из почты")
        hbox.addWidget(button1)
        hbox.addWidget(button2)
        hbox.addWidget(button3)
        # hbox.addWidget(button4)

        
        self.lbl_object = QLabel("Не выбрано")
        self.lbl_subobject = QLabel("Не выбрано")
        self.lbl_attempts = QLabel("0/0")

        self.stacked_widget = QStackedWidget()

        # Создаем страницы
        self.password_page = self.create_password_page()
        self.voice_page = self.create_voice_page()
        self.qr_code_page = self.create_qr_code_page()
        # self.email_code_page = self.create_email_code_page()

        self.stacked_widget.addWidget(self.password_page)
        self.stacked_widget.addWidget(self.voice_page)
        self.stacked_widget.addWidget(self.qr_code_page)
        # self.stacked_widget.addWidget(self.email_code_page)
        button1.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))
        button2.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(1))
        button3.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(2))
        # button4.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(3))
        
        self.test_btn = QPushButton("Проверить доступ")
        self.test_btn.clicked.connect(self.test_access)
        
        layout.addRow("Выберите тип входа:", hbox)
        layout.addRow("Объект:", self.lbl_object)
        layout.addRow("Подобъект:", self.lbl_subobject)
        layout.addRow("Попытки:", self.lbl_attempts)
        layout.addRow(self.stacked_widget)
        layout.addRow(self.test_btn)
        
        self.test_frame.setLayout(layout)
        self.test_frame.setEnabled(False)

    def create_password_page(self):
        page = QWidget()
        layout = QFormLayout()

        self.login_input = QLineEdit()
        self.login_input.setClearButtonEnabled(True)
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setClearButtonEnabled(True)
        self.toggle_password_action = QAction(self.style().standardIcon(QStyle.StandardPixmap.SP_DialogApplyButton), "Показать пароль", self.password_input)

        self.toggle_password_action.triggered.connect(
                lambda: toggle_password_visibility(self.password_input)
        )
        self.password_input.addAction(
                self.toggle_password_action,
                QLineEdit.ActionPosition.TrailingPosition
        )

        layout.addRow("Логин:", self.login_input)
        layout.addRow("Пароль:", self.password_input)

        page.setLayout(layout)
        return page

    def create_voice_page(self):
        page = QWidget()
        layout = QVBoxLayout()

        self.voice_button = QPushButton('Загрузить голос', self)
        self.voice_button.clicked.connect(self.select_voice_file)

        self.voice_field = QLineEdit(self)
        self.voice_field.setPlaceholderText('Загрузите голос, чтоб войти.')
        self.voice_field.setClearButtonEnabled(True)

        layout.addWidget(self.voice_field)
        layout.addWidget(self.voice_button)

        page.setLayout(layout)
        return page

    def create_qr_code_page(self):
        page = QWidget()
        layout = QVBoxLayout()

        self.qr_button = QPushButton('Сканировать QR-код', self)
        self.qr_button.clicked.connect(self.select_qr_file)

        self.qr_field = QLineEdit(self)
        self.qr_field.setPlaceholderText('Просканируйте QR-код, чтоб войти.')
        self.qr_field.setClearButtonEnabled(True)

        layout.addWidget(self.qr_field)
        layout.addWidget(self.qr_button)
        page.setLayout(layout)
        return page

    # def create_email_code_page(self):
    #     page = QWidget()
    #     layout = QVBoxLayout()
    #     layout.addWidget(QLabel("Страница для ввода кода из почты"))
    #     page.setLayout(layout)
    #     return page

    def create_menu(self):
        # Создаем меню
        menu_bar = self.menuBar()
        # Создаем меню "File"
        file_menu = menu_bar.addMenu("File")
        # Создаем действия для меню "File"
        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)

        qr_code_gen_action = QAction("Сгенерировать QR-код", self)
        qr_code_gen_action.triggered.connect(self.generate_qr)
        menu_bar.addAction(qr_code_gen_action)

    def load_objects(self):
        self.object_controller = ObjectController()
        self.objects = self.object_controller.get_objects()

    def select_object(self):
        dialog = ObjectSelectionDialog(self, self.objects)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.selected_object = dialog.selected_object
            self.subobject_btn.setEnabled(True)
            self.update_ui_state()

    def select_subobject(self):
        dialog = SubobjectSelectionDialog(self, self.selected_object.id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.selected_subobject = dialog.selected_subobject
            self.test_frame.setEnabled(True)
            self.update_ui_state()

    def update_ui_state(self):
        if self.selected_object:
            self.lbl_object.setText(self.selected_object.name)
        if self.selected_subobject:
            self.lbl_subobject.setText(self.selected_subobject.name)
            attempts = f"{self.selected_subobject.current_attempts}/{self.selected_subobject.max_attempts}"
            self.lbl_attempts.setText(attempts)
            self.update_alarm_status()

    def init_alarm_ui(self):
        # Панель тревоги
        self.alarm_label = QLabel("ТРЕВОГА! СИСТЕМА ЗАБЛОКИРОВАНА!")
        self.alarm_label.setStyleSheet("""
            QLabel {
                color: white;
                background-color: red;
                font-size: 24px;
                padding: 20px;
                qproperty-alignment: AlignCenter;
            }
        """)
        self.alarm_label.hide()
        
        # Кнопка сброса для админа
        self.reset_btn = QPushButton("Сбросить тревогу")
        self.reset_btn.clicked.connect(self.reset_alarm)
        self.reset_btn.hide()
        
        # Добавляем элементы в layout
        self.centralWidget().layout().insertWidget(0, self.alarm_label)
        self.centralWidget().layout().addWidget(self.reset_btn)

    def check_user_roles(self):
        controller = UserController()
        _, roles = controller.get_user_with_roles(self.user_id)
        return "admin" in roles

    def update_alarm_status(self):
        color = "#ff0000" if self.selected_subobject.alarm else "#00ff00"
        self.lbl_attempts.setStyleSheet(f"color: {color};")
        if self.selected_subobject.alarm:
            self.alarm_label.show()
            self.test_btn.setEnabled(False)
            self.reset_btn.setVisible(self.is_admin)
            # self.play_alarm_sound()
        else:
            self.alarm_label.hide()
            self.reset_btn.hide()
            is_open = self.selected_subobject.is_open
            self.test_btn.setEnabled(not is_open)

    def play_alarm_sound(self):
        # Для воспроизведения звука
        QSound.play("alarm.wav")

    def reset_alarm(self):
        controller = AccessController()
        controller.reset_alarm(self.selected_subobject.id)
        self.selected_subobject.alarm = False
        self.selected_subobject.current_attempts = 0
        self.update_ui_state()

    def generate_qr(self):
        # Ввод данных для QR-кода
        data, ok = QInputDialog.getText(self, 'Ввод данных для генерации QR-кода', 'Введите данные для кодирования:')
        if not ok:
           return
        if not data:
            show_error('Данные не должны быть пустыми. Введите их для дальнейшей генерации QR-кодв')
            return self.generate_qr()

        # Ввод параметров QR-кода
        version, ok = QInputDialog.getInt(self, 'Ввод версии', 'Введите версию (1-40):', 1, 1, 40)
        if not ok:
            return

        error_correction, ok = QInputDialog.getItem(self, 'Ввод уровня исправления ошибок', 'Выберите уровень исправления ошибок:', ['L', 'M', 'Q', 'H'], 0, False)
        if not ok:
            return

        box_size, ok = QInputDialog.getInt(self, 'Ввод размера ячейки', 'Введите размер ячейки:', 10, 1, 100)
        if not ok:
            return

        border, ok = QInputDialog.getInt(self, 'Ввод размера границы', 'Введите размер границы:', 4, 0, 10)
        if not ok:
            return

        # Генерация QR-кода
        qr = qrcode.QRCode(
            version=version,
            error_correction=qrcode.constants.ERROR_CORRECT_L if error_correction == 'L' else
            qrcode.constants.ERROR_CORRECT_M if error_correction == 'M' else
            rcode.constants.ERROR_CORRECT_Q if error_correction == 'Q' else
            qrcode.constants.ERROR_CORRECT_H,
            box_size=box_size,
            border=border,
        )
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill='black', back_color='white')

        # Сохранение QR-кода
        file_name, _ = QFileDialog.getSaveFileName(self, "Сохранить QR код", "", "PNG Файлы (*.png);;Все Файлы (*)")
        if file_name:
            img.save(file_name)
        else:
            QMessageBox.warning(self, "Внимание!", 'Операция сохранения отменена')

    # def print_user_roles(self):
    #     """Получаем и выводим роли пользователя"""
    #     controller = UserController()
    #     user, roles = controller.get_user_with_roles(self.user_id)
    #     ic(f"Пользователь: {user.username}")
    #     ic(f"Роли: {', '.join(roles)}")

    def test_access(self):
        controller = AccessController()

        current_index = self.stacked_widget.currentIndex()
        match current_index:
            case 0:
                # Для обработки страницы "Пароль"
                success = controller.check_access(
                    self.selected_subobject.id,
                    self.login_input.text(),
                    self.password_input.text()
                )
            case 1:
                try:
                    success = controller.check_access_voice(
                        self.selected_subobject.id,
                        self.voice_field.text()
                    )
                except Exception as e:
                    show_error(str(e))
                    success = "Ошибка"
            case 2:
                # Для обработки страницы "QR-код"
                try:
                    success = controller.check_access_qr(
                        self.selected_subobject.id,
                        self.qr_field.text()
                    )
                except Exception as e:
                    show_error(str(e))
                    success = "Ошибка"
            # case 3:
                # Для обработки страницы "Код из почты"
                # success = "Ошибка"
            case _:
                ic("Неизвестная страница")
                # Для обработки неизвестной страницы
        # Обновляем объект из БД
        with SessionLocal() as session:
            self.selected_subobject = session.merge(self.selected_subobject)
            session.refresh(self.selected_subobject)
        
        if success:
            if success == "Ошибка":
                return self.update_ui_state()
            self.handle_successful_access()
            self.login_input.clear()
            self.password_input.clear()
            self.voice_field.clear()
            self.qr_field.clear()
        else:
            QMessageBox.warning(self, "Ошибка", "Доступ запрещен!")
            self.update_ui_state()

    def select_voice_file(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Выберите файл OGG", "", "OGG Файлы (*.ogg);;Все Файлы (*)")
        if file_name:
            self.voice_field.setText(file_name)

    def select_qr_file(self):
        file_name, _ = QFileDialog.getOpenFileName(self, "Выберите файл", "", "Картинки (*.png *.xpm *.jpg *.jpeg);;Все Файлы (*)")
        if file_name:
            self.qr_field.setText(file_name)

    def handle_successful_access(self):
        """Обработка успешного доступа"""
        # Принудительная блокировка кнопки
        self.test_btn.setEnabled(not self.selected_subobject.is_open)
        QApplication.processEvents()
        
        # Запуск таймера
        self.start_auto_close_timer( self.selected_subobject.id,  self.selected_subobject.auto_close_time)

        # Обновление только статуса попыток
        self.lbl_attempts.setText(f"0/{self.selected_subobject.max_attempts}")
        self.lbl_attempts.setStyleSheet("color: green;")
        
        # Показ сообщения
        msg = QMessageBox(self)
        msg.setWindowTitle("🚪 Доступ открыт")
        msg.setText(
            f"Добро пожаловать в <b>{self.selected_subobject.name}</b>!\n"
            # f"Автозакрытие через {self.selected_subobject.auto_close_time // 60} минут"
        )
        msg.show()

    def reactivate_access(self, selected_subobject: SubObject):
        """Активация кнопки только по таймеру"""
        if self.selected_subobject:
            if self.selected_subobject.id == selected_subobject.id:
                 self.test_btn.setEnabled(not selected_subobject.is_open)
        
        msg = QMessageBox(self)
        msg.setText(
            f"Доступ к <b>{selected_subobject.name}</b> закрыт!\n"
            # "Автоматическая блокировка сработала через "
            # f"{self.selected_subobject.auto_close_time // 60} мин."
        )
        msg.setWindowTitle("⏱ Время истекло")
        msg.exec()

    def show_main_validation_errors(self, e: ValidationError):
        error_messages = []
        
        for error in e.errors():
            field_name = error['loc'][0]
            message = error['msg']
            error_messages.append(f"{field_name}: {message}")
        
        show_error( "\n".join(error_messages), self, "Ошибка валидации")

class ObjectSelectionDialog(QDialog):
    def __init__(self, parent, objects):
        super().__init__(parent)
        self.setWindowTitle("Выбор объекта")
        self.objects = objects
        self.selected_object = None

        self.init_ui()

    def init_ui(self):
        list_widget = QListWidget()
        for obj in self.objects:
            list_widget.addItem(obj.name)

        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btn_box.accepted.connect(self.accept)
        btn_box.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addWidget(list_widget)
        layout.addWidget(btn_box)
        self.setLayout(layout)

    def accept(self):
        selected = self.layout().itemAt(0).widget().currentRow()
        if 0 <= selected < len(self.objects):
            self.selected_object = self.objects[selected]
        super().accept()

class SubobjectSelectionDialog(QDialog):
    def __init__(self, parent, object_id):
        super().__init__(parent)
        self.setWindowTitle("Выбор подобъекта")
        self.object_id = object_id
        self.selected_subobject = None

        self.init_ui()

    def init_ui(self):
        object_controller = ObjectController()
        subs = object_controller.get_subobjects(self.object_id)
        list_widget = QListWidget()
        for sub in subs:
            list_widget.addItem(f"{sub.name} (макс. попыток: {sub.max_attempts})")

        btn_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btn_box.accepted.connect(self.accept)
        btn_box.rejected.connect(self.reject)

        layout = QVBoxLayout()
        layout.addWidget(list_widget)
        layout.addWidget(btn_box)
        self.setLayout(layout)

    def accept(self):
        selected = self.layout().itemAt(0).widget().currentRow()
        object_controller = ObjectController()
        subs = object_controller.get_subobjects(self.object_id)
        if 0 <= selected < len(subs):
            self.selected_subobject = subs[selected]
        super().accept()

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
        self.login_username.setText("weefsdxcfsd1A+")
        
        self.login_password = QLineEdit()
        self.login_password.setClearButtonEnabled(True)
        self.login_password.setPlaceholderText("Пароль")
        self.login_password.setEchoMode(QLineEdit.EchoMode.Password)
        self.login_password.setText("weefsdxcfsd1A+")
        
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
            action.triggered.connect(lambda _, f=field: toggle_password_visibility(f))
            field.addAction(action, QLineEdit.ActionPosition.TrailingPosition)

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
        try:
            data = LoginFormData(
                username=self.login_username.text(),
                password=self.login_password.text()
            )
            user = self.controller.authenticate_user(data.username, data.password)
            if user:
                self.controller.add_access_log(user.id, "login_success", True)
                self.login_success.emit(user.id)
                self.close()
            else:
                self.controller.add_access_log(0, "login_failed", False)
                show_error("Неверные учетные данные")
        except ValidationError as e:
            self.show_auth_validation_errors(e, is_login=True)

    def handle_register(self):
        try:
            data = RegisterFormData(
                username=self.reg_username.text().strip(),
                email=self.reg_email.text().strip(),
                password=self.reg_password.text(),
                password_confirm=self.reg_confirm_password.text()
            )
            
            result = self.controller.register_user(
                username=data.username,
                email=data.email,
                password=data.password
            )
            
            if result:
                self.register_success.emit()
                self.toggle_pages()
                show_success("Регистрация успешна! Теперь выполните вход")
            else:
                show_error("Ошибка регистрации: Пользователь уже существует")
                
        except ValidationError as e:
            self.show_auth_validation_errors(e, is_login=False)

    def show_auth_validation_errors(self, e: ValidationError, is_login: bool):
        error_messages = []
        field_mapping = {
            'username': self.login_username if is_login else self.reg_username,
            'password': self.login_password if is_login else self.reg_password,
            'email': self.reg_email,
            'password_confirm': self.reg_confirm_password
        }
        
        # Сбрасываем стили
        for field in field_mapping.values():
            if field: field.setStyleSheet("")
        
        for error in e.errors():
            field_name = error['loc'][0]
            message = error['msg']
            error_messages.append(f"{field_name}: {message}")
            
            # Подсветка полей с ошибками
            if field := field_mapping.get(field_name):
                field.setStyleSheet("border: 2px solid red;")
                if hasattr(field, 'setToolTip'):
                    field.setToolTip(message)
        
        show_error( "\n".join(error_messages), self, "Ошибка валидации")