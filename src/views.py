# import sys
# from PyQt6.QtWidgets import (QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget, QMenuBar,
#     QWidget, QStackedWidget, QVBoxLayout, QHBoxLayout,
#     QLineEdit, QPushButton, QLabel, QCheckBox, QSizePolicy,
#     QMessageBox, QStyle, QDialog, QComboBox, QFrame, QFormLayout, QGroupBox, QListWidget, QDialogButtonBox, QFileDialog, QInputDialog
# )
# from PyQt6.QtCore import Qt, pyqtSignal, QTimer
# from PyQt6.QtGui import QIcon, QAction
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6.QtGui import *
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtSvgWidgets import QSvgWidget
import sys
import os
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

# Ресурсы и стили =============================================================
STYLE = {
    "primary": "#0ea5e9",
    "primary_dark": "#0369a1",
    "secondary": "#2dd4bf",
    "danger": "#dc2626",
    "success": "#16a34a",
    "shadow": "rgba(0, 0, 0, 0.1)"
}

LIGHT_THEME = f"""

    QWidget {{
        background-color: #ffffff;
        color: #1e293b;
    }}
    QLineEdit {{
        border: 1px solid #cbd5e1;
        border-radius: 8px;
        padding: 12px;
        font-size: 16px;
    }}
     QLineEdit:focus {{
        border: 2px solid {STYLE['primary']};
    }}
    QLineEdit::placeholder {{
        color: #5c5c5c; /* Темно-серый для светлой темы */
    }}
    QPushButton {{
        background-color: {STYLE['primary']};
        color: white;
        border-radius: 8px;
        padding: 12px;
        font-size: 16px;
        font-weight: 500;
    }}
    QPushButton:hover {{
        background-color: #0284c7;
    }}
    .auth-side {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 {STYLE['primary']}, stop:1 #2dd4bf);
    }}
    .dark .auth-side {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 {STYLE['primary_dark']}, stop:1 #0d9488);
    }}

    QScrollBar:vertical {{
        background: #f1f5f9;
        width: 20px;
        margin: 2px;
        border-radius: 1px;
    }}
    QScrollBar::handle:vertical {{
        background: {STYLE['primary']};
        min-height: 10px;
        border-radius: 5px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        background: none;
    }}

    QToolButton {{
         background: transparent;
         border: none;
         padding: 4px;
     }}

     QMainWindow {{
         background: #f8fafc;
     }}
     
     QToolBar {{
         background: transparent;
         border: none;
         padding: 8px 20px;
     }}

    .toolbar_logo {{
        color:black;
        font-size: 24px; font-weight: bold; background: transparent;
    }}

    QToolButton {{
         padding: 8px 16px;
         margin: 0 5px;
         background: transparent;
         border: none;
         border-bottom: 2px solid transparent;
     }}
    QToolButton:hover {{
         border-bottom: 2px solid black;
     }}
    QToolButton:pressed {{
         border-bottom: 2px solid #0ea5e9;
     }}

     QAction {{
         color: white;
         padding: 8px 16px;
         margin: 0 5px;
         background: transparent;
         border: none;
         border-bottom: 2px solid transparent;
     }}
     QAction:hover {{
         border-bottom: 2px solid white;
     }}
     QAction:pressed {{
         border-bottom: 2px solid #0ea5e9;
     }}

     QGroupBox {{
         background: white;
         border-radius: 12px;
         border: 1px solid #e2e8f0;
         margin-top: 20px;
         font-weight: 700;
         font-size: 22px;
         color: black;
     }}
     QGroupBox::title {{
         subcontrol-origin: margin;
         left: 10px;
         padding: 0 5px;
     }}

     /* Disabled состояния */
     QPushButton:disabled {{
         background: #e2e8f0;
         color: #94a3b8;
         border-color: #cbd5e1;
     }}
     QLineEdit:disabled {{
         background: #f8fafc;
         color: #94a3b8;
         border: 1px solid #e2e8f0;
     }}
     QGroupBox:disabled {{
         color: #94a3b8;
         border-color: #cbd5e1;
     }}
     QLabel:disabled {{
         color: #94a3b8;
         opacity: 0.7;
     }}
     QToolButton:disabled {{
         color: #94a3b8;
         border-bottom: none !important;
     }}

     QLabel {{
        font-size: 16px;
    }}

    QLabel.attempts_counter {{
        color: green;
    }}

    QLabel.attempts_counter_alarm {{
        color: darkred;
    }}

"""

DARK_THEME = f"""
    QWidget {{
        background-color: #1e293b;
        color: #f1f5f9;
    }}
    QLineEdit {{
        border: 1px solid #475569;
        background-color: #334155;
        border-radius: 8px;
        padding: 12px;
        font-size: 16px;
    }}
     QLineEdit:focus {{
        border: 2px solid {STYLE['primary_dark']};
    }}
    QLineEdit::placeholder {{
        color: #a0a0a0; /* Темно-серый для светлой темы */
    }}
    QPushButton {{
        background-color: {STYLE['primary_dark']};
        color: white;
        border-radius: 8px;
        padding: 12px;
        font-size: 16px;
        font-weight: 500;
    }}
    QPushButton:hover {{
        background-color: #0284c7;
    }}
    .auth-side {{
        background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
            stop:0 {STYLE['primary_dark']}, stop:1 #0d9488);
    }}

    QScrollBar:vertical {{
        background: #f1f5f9;
        width: 20px;
        margin: 2px;
        border-radius: 1px;
    }}
    QScrollBar::handle:vertical {{
        background: {STYLE['primary_dark']};
        min-height: 10px;
        border-radius: 5px;
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        background: none;
    }}

    QToolButton {{
         background: transparent;
         border: none;
         padding: 4px;
        font-size: 16px;
     }}


    QMainWindow {{
        background: #f8fafc;
    }}
    
    QToolBar {{
        background: #1F2937;
        border: none;
        padding: 8px 20px;
    }}

    .toolbar_logo {{
        color:white;
        font-size: 24px; font-weight: bold; background: transparent;
    }}

    QToolButton {{
         color: white;
         padding: 8px 16px;
         margin: 0 5px;
         background: transparent;
         border: none;
         border-bottom: 2px solid transparent;
     }}
    QToolButton:hover {{
         border-bottom: 2px solid white;
     }}
    QToolButton:pressed {{
         border-bottom: 2px solid #0ea5e9;
     }}

    QGroupBox {{
        background: #1F2937;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
        margin-top: 20px; 
        font-weight: 700;
        font-size: 20px;
        color: white;   
        }}
    QGroupBox::title {{
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 5px;

    }}

     /* Disabled состояния */
     QPushButton:disabled {{
         background: darkgrey;
         color: black;
         border-color: #cbd5e1;
     }}
     QLineEdit:disabled {{
         background: darkgrey;
         color: black;
         border: 1px solid #e2e8f0;
     }}
     QGroupBox:disabled {{
         color: darkgrey;
         border-color: #cbd5e1;
     }}
     QLabel:disabled {{
         color: darkgrey;
         opacity: 0.7;
     }}
     QToolButton:disabled {{
         color: darkgrey;
         border-bottom: none !important;
     }}

     QLabel {{
        font-size: 16px;
        }}

    QLabel.attempts_counter {{
        color: #00ff00;
    }}

    QLabel.attempts_counter_alarm {{
        color: red;
    }}
"""

# Кастомные виджеты ============================================================
class InputField(QWidget):
    def __init__(self, placeholder="", is_password=False, parent=None):
        super().__init__(parent)
        self.is_password = is_password
        self.layout = QHBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)
        
        self.line_edit = QLineEdit()
        self.line_edit.setPlaceholderText(placeholder)
        self.line_edit.setClearButtonEnabled(True)
        # self.line_edit.setAttribute(Qt.WidgetAttribute.WA_MacShowFocusRect, False)
        self.line_edit.setStyleSheet("padding-right: 60px;")
         # Контейнер для кнопок
        btn_container = QWidget()
        btn_layout = QHBoxLayout(btn_container)
        btn_layout.setContentsMargins(0, 0, 8, 0)
        btn_layout.setSpacing(8)
        
        if self.is_password:
            self.toggle_btn = QToolButton()
            self.toggle_btn.setText("🔒")  # Символ глаза
            self.toggle_btn.setStyleSheet("color: " + STYLE['primary'] + ";")
            self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            self.toggle_btn.clicked.connect(self.toggle_password)
            
            btn_layout.addWidget(self.toggle_btn)

        self.layout.addWidget(self.line_edit)
        self.layout.addWidget(btn_container, alignment=Qt.AlignmentFlag.AlignRight)
        
        self.setStyleSheet("""
            QToolButton { 
                background: transparent; 
                border: none; 
                padding: 4px;
            }
        """)

    def toggle_password(self):
        if self.line_edit.echoMode() == QLineEdit.EchoMode.Normal:
            self.line_edit.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_btn.setText("🔒")
        else:
            self.line_edit.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_btn.setText("🔓")

    @property
    def text(self):
        return self.line_edit.text()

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

        self.setWindowTitle("УберСКУД — Управление доступом")
        self.setWindowIcon(QIcon("images/logo.png"))
        # self.setMinimumSize(1024, 768)

        # Инициализация скроллируемой области
        self.init_scroll_area()
        
        # Инициализация UI компонентов
        # Создаем меню
        self.init_ui()
        self.setup_effects()
        # self.create_menu()
        self.load_objects()
        self.update_ui_state()

        self.is_admin = self.check_user_roles()
        self.init_alarm_ui()

        self.timers = {}
        self.load_open_subobjects()

    def init_scroll_area(self):
        """Инициализация скроллируемой области"""
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # Создаем контейнерный виджет для скролла
        self.container = QWidget()
        self.scroll.setWidget(self.container)
        self.setCentralWidget(self.scroll)
        
        # Основной layout контейнера
        self.main_layout = QVBoxLayout(self.container)
        self.main_layout.setContentsMargins(20, 20, 20, 20)
        self.main_layout.setSpacing(15)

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
        # Навбар
        toolbar = QToolBar()
        toolbar.setMovable(False)
        
        # Логотип
        logo = QLabel("🛡️ УберСКУД")
        logo.setProperty("class", "toolbar_logo")
        toolbar.addWidget(logo)
        
        toolbar.addSeparator()
        
        # Кнопки меню
        self.qr_action = QAction("🎴 Генератор QR-кода", self)
        self.qr_action.triggered.connect(self.generate_qr)
        toolbar.addAction(self.qr_action)
        
        self.logout_action = QAction("🚪 Выход", self)
        self.logout_action.triggered.connect(self.close)
        toolbar.addAction(self.logout_action)
        
        self.addToolBar(toolbar)

        # Основной контент
        # central_widget = QWidget()
        # self.setCentralWidget(central_widget)
        # layout = QVBoxLayout(central_widget)
        
        # Секция выбора объектов
        self.object_selector = self.create_selector("🏢 Выберите объект", self.select_object)
        self.subobject_selector = self.create_selector("🚪 Выберите подобъект", self.select_subobject)
        self.subobject_selector.setEnabled(False)
        
        self.main_layout.addWidget(self.object_selector)
        self.main_layout.addWidget(self.subobject_selector)
        
        # Панель доступа
        self.access_panel = self.create_access_panel()
        self.access_panel.setEnabled(False)
        self.main_layout.addWidget(self.access_panel)
        
        # Сообщения
        self.alert_widget = self.create_alert_widget()
        self.success_widget = self.create_success_widget()
        self.main_layout.addWidget(self.alert_widget)
        self.main_layout.addWidget(self.success_widget)

    def create_selector(self, text, callback):
        btn = QPushButton(text)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)
        btn.setFixedHeight(45)
        btn.clicked.connect(callback)
        
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(STYLE['shadow']))
        shadow.setOffset(0, 3)
        btn.setGraphicsEffect(shadow)
        
        return btn

    def create_access_panel(self):
        panel = QGroupBox("🔐 Методы доступа")
        
        layout = QVBoxLayout()
        
        # Табы методов
        self.tab_bar = QButtonGroup()
        self.tab_bar.setExclusive(True)
        tabs = QHBoxLayout()

        self.stacked_forms = QStackedWidget()
        
        self.btn_password = QPushButton("🔑 Пароль")
        self.btn_password.setCheckable(True)
        self.btn_password.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_password.setStyleSheet("""
            QPushButton {
                background: #0ea5e9;
                color: #f1f5f9;
                border: 2px solid #0ea5e9;
                border-radius: 20px;
                padding: 8px 20px;
            }
            QPushButton:hover {
                background: #0369a1;
                border-color: #0369a1;
            }
            QPushButton:checked {
                background: #0369a1;
                border-color: #0369a1;
            }
        """)
        self.btn_password.clicked.connect(lambda: self.stacked_forms.setCurrentIndex(0))
        tabs.addWidget(self.btn_password)

        # Кнопка голоса
        self.btn_voice = QPushButton("🎤 Голос")
        self.btn_voice.setCheckable(True)
        self.btn_voice.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_voice.setStyleSheet("""
            QPushButton {
                background: #22c55e;
                color: #f0fdf4;
                border: 2px solid #22c55e;
                border-radius: 20px;
                padding: 8px 20px;
            }
            QPushButton:hover {
            background: #16a34a;
            border-color: #16a34a;
            }
            QPushButton:checked {
                background: #16a34a;
                border-color: #16a34a;
            }
        """)
        self.btn_voice.clicked.connect(lambda: self.stacked_forms.setCurrentIndex(1))
        tabs.addWidget(self.btn_voice)

        # Кнопка QR-кода
        self.btn_qr = QPushButton("📷 QR-код")
        self.btn_qr.setCheckable(True)
        self.btn_qr.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_qr.setStyleSheet("""
            QPushButton {
                background: #38bdf8;
                color: #f0f9ff;
                border: 2px solid #38bdf8;
                border-radius: 20px;
                padding: 8px 20px;
            }
            QPushButton:hover {
                background: #0ea5e9;
                border-color: #0ea5e9;
            }
            QPushButton:checked {
                background: #0ea5e9;
                border-color: #0ea5e9;
            }
        """)
        self.btn_qr.clicked.connect(lambda: self.stacked_forms.setCurrentIndex(2))
        self.tab_bar.addButton(self.btn_password, 0)
        self.tab_bar.addButton(self.btn_voice, 1)
        self.tab_bar.addButton(self.btn_qr, 2)
        self.tab_bar.buttons()[0].setChecked(True)
        tabs.addWidget(self.btn_qr)
        
        layout.addLayout(tabs)
        self.lbl_object = QLabel("Объект: Не выбран")
        self.lbl_subobject = QLabel("Подобъект: Не выбран")
        self.lbl_attempts = QLabel("Попытки: 0/0")
        layout.addWidget(self.lbl_object)
        layout.addWidget(self.lbl_subobject)
        layout.addWidget(self.lbl_attempts)
        
        # Формы доступа
        self.stacked_forms.addWidget(self.create_password_form())
        self.stacked_forms.addWidget(self.create_voice_form())
        self.stacked_forms.addWidget(self.create_qr_form())
        
        layout.addWidget(self.stacked_forms)
        
        # Кнопка доступа
        self.access_btn = QPushButton("🔄 Получить доступ")
        self.access_btn.clicked.connect(self.test_access)
        self.access_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.access_btn.setStyleSheet(f"""
            padding: 12px;
            font-size: 18px;
            border-radius: 8px;
        """) #  background: {STYLE['primary']};  color: white;
        layout.addWidget(self.access_btn)
        
        panel.setLayout(layout)
        return panel

    def create_password_form(self):
        form = QWidget()
        layout = QFormLayout()

        self.login_input = QLineEdit()
        self.login_input.setPlaceholderText("Введите логин доступа")
        self.login_input.setClearButtonEnabled(True)
        
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("Введите пароль доступа")
        self.password_input.setClearButtonEnabled(True)
        
        # Кнопка показа пароля
        self.toggle_btn = QPushButton("🔒")
        self.toggle_btn.setFlat(True)
        self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.toggle_btn.clicked.connect(lambda: self.toggle_password_visibility(self.password_input))
        
        hbox = QHBoxLayout()
        layout.addRow("Логин:", self.login_input)
        hbox.addWidget(self.password_input)
        hbox.addWidget(self.toggle_btn)
        
        layout.addRow("🔒 Пароль:", hbox)
        form.setLayout(layout)
        return form

    def toggle_password_visibility(self, field):
        if self.password_input.echoMode() == QLineEdit.EchoMode.Normal:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.toggle_btn.setText("🔒")
        else:
            self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
            self.toggle_btn.setText("🔓")

    def create_voice_form(self):
        form = QWidget()
        layout = QVBoxLayout()
        
        self.voice_btn = QPushButton("🎤 Загрузить голос")
        self.voice_btn.clicked.connect(self.select_voice_file)
        # self.voice_btn.setStyleSheet("""
        #     background: #f0fdf4;
        #     color: #16a34a;
        #     border: 2px solid #22c55e;
        # """)
        self.voice_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        self.voice_field = QLineEdit(self)
        self.voice_field.setPlaceholderText('Загрузите голос, чтоб войти')
        self.voice_field.setClearButtonEnabled(True)
        
        layout.addWidget(self.voice_field)
        layout.addWidget(self.voice_btn)
        form.setLayout(layout)
        return form

    def create_qr_form(self):
        form = QWidget()
        layout = QVBoxLayout()
        
        self.qr_btn = QPushButton("📷 Сканировать QR-код")
        # self.qr_btn.setStyleSheet("""
        #     background: #f0f9ff;
        #     color: #0ea5e9;
        #     border: 2px solid #38bdf8;
        # """)
        self.qr_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.qr_btn.clicked.connect(self.select_qr_file)

        self.qr_field = QLineEdit(self)
        self.qr_field.setPlaceholderText('Просканируйте QR-код, чтоб войти.')
        self.qr_field.setClearButtonEnabled(True)
        
        layout.addWidget(self.qr_field)
        layout.addWidget(self.qr_btn)
        form.setLayout(layout)
        return form

    def create_alert_widget(self):
        widget = QWidget()
        widget.setStyleSheet("""
            background: #fef2f2;
            border-left: 4px solid #dc2626;
            border-radius: 4px;
            padding: 12px;
        """)
        layout = QHBoxLayout(widget)
        
        icon = QLabel("⚠️")
        icon.setStyleSheet("font-size: 24px;")
        
        text = QLabel("Ошибка доступа")
        text.setStyleSheet("color: #dc2626; font-weight: 500;")
        
        layout.addWidget(icon)
        layout.addWidget(text)
        widget.hide()
        return widget

    def create_success_widget(self):
        widget = QWidget()
        widget.setStyleSheet("""
            background: #f0fdf4;
            border-left: 4px solid #16a34a;
            border-radius: 4px;
            padding: 12px;
        """)
        layout = QHBoxLayout(widget)
        
        icon = QLabel("✅")
        icon.setStyleSheet("font-size: 24px;")
        
        text = QLabel("Доступ разрешен")
        text.setStyleSheet("color: #16a34a; font-weight: 500;")
        
        layout.addWidget(icon)
        layout.addWidget(text)
        widget.hide()
        return widget

    def setup_effects(self):
        # Анимация встряски для ошибок
        self.shake_animation = QPropertyAnimation(self.alert_widget, b"pos")
        self.shake_animation.setDuration(500)
        
        # Анимация пульсации для успеха
        self.pulse_animation = QPropertyAnimation(self.success_widget, b"windowOpacity")
        self.pulse_animation.setDuration(2000)
        self.pulse_animation.setLoopCount(3)
        self.pulse_animation.setStartValue(1.0)
        self.pulse_animation.setEndValue(0.4)

    # def create_menu(self):
    #     # Создаем меню
    #     menu_bar = self.menuBar()
    #     # Создаем меню "File"
    #     file_menu = menu_bar.addMenu("File")
    #     # Создаем действия для меню "File"
    #     exit_action = QAction("Exit", self)
    #     exit_action.triggered.connect(self.close)
    #     file_menu.addAction(exit_action)

    #     qr_code_gen_action = QAction("Сгенерировать QR-код", self)
    #     qr_code_gen_action.triggered.connect(self.generate_qr)
    #     menu_bar.addAction(qr_code_gen_action)

    def load_objects(self):
        self.object_controller = ObjectController()
        self.objects = self.object_controller.get_objects()

    def select_object(self):
        dialog = ObjectSelectionDialog(self, self.objects)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.selected_object = dialog.selected_object
            self.subobject_selector.setEnabled(True)
            self.update_ui_state()

    def select_subobject(self):
        dialog = SubobjectSelectionDialog(self, self.selected_object.id)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.selected_subobject = dialog.selected_subobject
            self.access_panel.setEnabled(True)
            self.update_ui_state()

    def update_ui_state(self):
        if self.selected_object:
            self.lbl_object.setText(f"Объект: {self.selected_object.name}")
        if self.selected_subobject:
            self.lbl_subobject.setText(f"Подобъект: {self.selected_subobject.name}")
            attempts = f"Попыток: {self.selected_subobject.current_attempts}/{self.selected_subobject.max_attempts}"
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
        self.reset_btn.clicked.setCursor(Qt.CursorShape.PointingHandCursor)
        self.reset_btn.hide()
        
        # Добавляем элементы в layout
        # self.centralWidget().layout().insertWidget(0, self.alarm_label)
        # self.centralWidget().layout().addWidget(self.reset_btn)
        self.main_layout.insertWidget(2, self.alarm_label)
        self.main_layout.addWidget(self.reset_btn)

    def check_user_roles(self):
        controller = UserController()
        _, roles = controller.get_user_with_roles(self.user_id)
        return "admin" in roles

    def update_alarm_status(self):
        color = "attempts_counter_alarm" if self.selected_subobject.alarm else "attempts_counter"
        ic(color)
        self.lbl_attempts.setProperty("class", color)
        self.lbl_attempts.style().unpolish(self.lbl_attempts)
        self.lbl_attempts.style().polish(self.lbl_attempts)
        self.lbl_attempts.update()
        if self.selected_subobject.alarm:
            self.alarm_label.show()
            self.access_btn.setEnabled(False)
            self.reset_btn.setVisible(self.is_admin)
            # self.play_alarm_sound()
        else:
            self.alarm_label.hide()
            self.reset_btn.hide()
            is_open = self.selected_subobject.is_open
            self.access_btn.setEnabled(not is_open)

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
            show_error('Данные не должны быть пустыми. Введите их для дальнейшей генерации QR-кода')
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

        current_index = self.stacked_forms.currentIndex()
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
        self.access_btn.setEnabled(not self.selected_subobject.is_open)
        QApplication.processEvents()
        
        # Запуск таймера
        self.start_auto_close_timer( self.selected_subobject.id,  self.selected_subobject.auto_close_time)

        # Обновление только статуса попыток
        self.lbl_attempts.setText(f"Попыток: 0/{self.selected_subobject.max_attempts}")
        self.lbl_attempts.setProperty("class", "attempts_counter")
        self.lbl_attempts.style().unpolish(self.lbl_attempts)
        self.lbl_attempts.style().polish(self.lbl_attempts)
        self.lbl_attempts.update()
        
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
                 self.access_btn.setEnabled(not selected_subobject.is_open)
        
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
        self.setWindowIcon(QIcon("images/logo.png"))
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
        self.setWindowIcon(QIcon("images/logo.png"))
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
        self.setWindowTitle("УберСКУД — Авторизация")
        self.setWindowIcon(QIcon("images/logo.png"))
        self.setMinimumSize(900, 540)
        self.init_ui()
        self.setup_effects()
        self.setup_controllers()

    def init_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)

        content = QWidget()

        main_layout = QHBoxLayout(content)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Левая панель
        left_panel = QWidget()
        left_panel.setProperty("class", "auth-side")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(40, 40, 40, 40)
        
        # Заголовок и изображение
        title = QLabel("УберСКУД")
        title.setStyleSheet("""
            font-size: 36px;
            font-weight: bold;
            color: white;
            background: transparent;
            margin-bottom: 16px;
        """)
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle = QLabel("""
            <html>
                <body style='text-align: center'>
                    <span style='font-size: 22px'>Автоматизированная система поддержки решений для</span><br>
                    <span style='font-size: 22px'>контроля доступа на объектах нового поколения</span>
                </body>
            </html>
        """)
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("""
            background: transparent;
            color: white;
            margin-bottom: 48px;
        """)

        
        image_label = QLabel()
        logo_pm = QPixmap("images/logo.png")
        logo_pm = logo_pm.scaled(logo_pm.width() // 2, logo_pm.height() // 2)
        image_label.setPixmap(logo_pm)
        image_label.setStyleSheet("""
            background: transparent;
            color: white;
            font-size: 96px;
            font-weight: bold;
        """)
        
        left_layout.addWidget(title)
        left_layout.addWidget(subtitle)
        left_layout.addWidget(image_label, alignment=Qt.AlignmentFlag.AlignCenter)
        left_layout.addStretch()

        # Правая панель
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(48, 48, 48, 48)
        right_layout.setSpacing(24)
        
        # Формы
        self.stacked_widget = QStackedWidget()
        self.login_form = self.create_login_form()
        self.register_form = self.create_register_form()
        
        self.stacked_widget.addWidget(self.login_form)
        self.stacked_widget.addWidget(self.register_form)
        
        # Переключатель форм
        self.toggle_btn = QPushButton("Нет аккаунта? Зарегистрируйтесь!")
        self.toggle_btn.setFlat(True)
        self.toggle_btn.setStyleSheet(f"""
            text-decoration: underline;
        """)
        self.toggle_btn.clicked.connect(self.toggle_forms)
        self.toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        
        right_layout.addWidget(self.stacked_widget)
        right_layout.addWidget(self.toggle_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        main_layout.addWidget(left_panel) # , stretch=49
        main_layout.addWidget(right_panel)
        scroll.setWidget(content)
        self.setLayout(QVBoxLayout())
        self.layout().addWidget(scroll)

    def create_login_form(self):
        form = QWidget()
        layout = QVBoxLayout(form)
        layout.setSpacing(16)
        
        title = QLabel("Вход в систему")
        title.setStyleSheet("font-size: 24px; font-weight: bold;")
        
        self.login_fio_input = InputField("Иванов Иван Иванович")
        self.login_password_input = InputField("••••••••", is_password=True)
        self.login_fio_input.line_edit.setText("weefsdxcfsd1A+")
        self.login_password_input.line_edit.setText("weefsdxcfsd1A+")
        self.login_password_input.line_edit.setEchoMode(QLineEdit.EchoMode.Password)

        self.login_btn = QPushButton("Войти →")
        self.login_btn.clicked.connect(self.handle_login)
        self.login_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_btn.setStyleSheet("font-weight: 700;")
        
        layout.addWidget(title)
        layout.addWidget(QLabel("Email"))
        layout.addWidget(self.login_fio_input)
        layout.addWidget(QLabel("Пароль"))
        layout.addWidget(self.login_password_input)
        layout.addWidget(self.login_btn)
        layout.addStretch()
        
        return form

    def create_register_form(self):
        form = QWidget()
        layout = QVBoxLayout(form)
        layout.setSpacing(16)
        
        title = QLabel("Регистрация")
        title.setStyleSheet("font-size: 24px; font-weight: bold;")
        
        self.fio_input = InputField("Иванов Иван Иванович")
        self.email_input = InputField("Ваша@Эл.Почта")
        self.password_input = InputField("••••••••", is_password=True)
        self.password_confirm = InputField("••••••••", is_password=True)
        self.password_input.line_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_confirm.line_edit.setEchoMode(QLineEdit.EchoMode.Password)
        
        self.reg_btn = QPushButton("Зарегистрироваться 👤➕")
        self.reg_btn.clicked.connect(self.handle_register)
        self.reg_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.reg_btn.setStyleSheet("font-weight: 700;")
        
        layout.addWidget(title)
        layout.addWidget(QLabel("ФИО"))
        layout.addWidget(self.fio_input)
        layout.addWidget(QLabel("Email"))
        layout.addWidget(self.email_input)
        layout.addWidget(QLabel("Пароль"))
        layout.addWidget(self.password_input)
        layout.addWidget(QLabel("Пароль"))
        layout.addWidget(self.password_confirm)
        layout.addWidget(self.reg_btn)
        layout.addStretch()
        
        return form

    def setup_effects(self):
        # Тени для элементов
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(STYLE['shadow']))
        shadow.setOffset(0, 4)
        self.stacked_widget.setGraphicsEffect(shadow)

    def toggle_forms(self):
        current_index = self.stacked_widget.currentIndex()
        new_index = 1 - current_index
        self.stacked_widget.setCurrentIndex(new_index)
        self.toggle_btn.setText("Уже есть аккаунт? Войдите!" if new_index == 1 else "Нет аккаунта? Зарегистрируйтесь!")

    def setup_controllers(self):
        self.controller = UserController()

    def handle_login(self):
        try:
            data = LoginFormData(
                username=self.login_fio_input.text,
                password=self.login_password_input.text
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
                username=self.fio_input.text,
                email=self.email_input.text,
                password=self.password_input.text,
                password_confirm=self.password_confirm.text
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
            'username': self.login_fio_input if is_login else self.fio_input,
            'password': self.login_password_input if is_login else self.password_input,
            'email': self.email_input,
            'password_confirm': self.password_confirm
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
                # field.line_edit.setStyleSheet("border: 2px solid red;")
                if hasattr(field, 'setToolTip'):
                    field.setToolTip(message)
        
        show_error( "\n".join(error_messages), self, "Ошибка валидации")