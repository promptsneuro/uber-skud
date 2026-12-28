import pytest
from unittest.mock import MagicMock
from PyQt6.QtCore import Qt
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.views import MainWindow

@pytest.fixture
def mock_controller(mocker):
    # Мокаем контроллеры, чтобы не зависеть от БД
    mocker.patch('src.views.UserController')
    controller = MagicMock()
    controller.get_user_with_roles.return_value = (
        MagicMock(username="testuser"), 
        ["user"]
    )
    return controller

def test_main_window_basic(qtbot, mock_controller):
    # Создаем окно с тестовым user_id
    window = MainWindow(user_id=1)
    qtbot.addWidget(window)  # Регистрируем окно для управления тестом
    
    # Проверяем базовые свойства
    assert window.isVisible()
    assert window.windowTitle() == "Access Control System"
    
    # Проверяем наличие основных элементов
    assert hasattr(window, 'object_btn')
    assert hasattr(window, 'subobject_btn')
    assert hasattr(window, 'test_frame')

def test_ui_elements(qtbot, mock_controller):
    window = MainWindow(user_id=1)
    qtbot.addWidget(window)
    
    # Проверяем состояние кнопок
    assert window.object_btn.isEnabled()
    assert not window.subobject_btn.isEnabled()
    assert not window.test_frame.isEnabled()
    
    # Проверяем начальные тексты
    assert window.lbl_object.text() == "Не выбрано"
    assert window.lbl_subobject.text() == "Не выбрано"

def test_alarm_ui(qtbot, mock_controller):
    window = MainWindow(user_id=1)
    qtbot.addWidget(window)
    
    # Проверяем элементы тревоги
    assert window.alarm_label.isHidden()
    assert window.reset_btn.isHidden()
    
    # Симулируем состояние тревоги
    window.selected_subobject = MagicMock(alarm=True)
    window.update_alarm_status()
    
    assert window.alarm_label.isVisible()
    assert not window.test_btn.isEnabled()

def test_admin_functionality(qtbot, mocker):
    # Мокаем админские права
    mocker.patch.object(MainWindow, 'is_admin', new_callable=lambda: True)
    
    window = MainWindow(user_id=1)
    qtbot.addWidget(window)
    
    # Проверяем кнопку сброса для админа
    window.selected_subobject = MagicMock(alarm=True)
    window.update_alarm_status()
    
    assert window.reset_btn.isVisible()