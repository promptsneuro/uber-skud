import sys
from PyQt6.QtWidgets import *
from PyQt6.QtTest import QTest
from PyQt6.QtCore import Qt

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.views import MainWindow

def test_main_window():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()

    # Проверяем, что окно открыто
    assert window.isVisible()

    # Проверяем заголовок окна
    assert window.windowTitle() == "Access Control System"

    # Проверяем наличие метки
    label = window.findChild(QLabel)
    assert label is not None
    assert label.text() == "Welcome to the Access Control System"

    # Закрываем окно
    # QTest.mouseClick(window.closeButton, Qt.LeftButton)

    # Убедимся, что приложение завершилось
    app.quit()
    app.processEvents()

if __name__ == "__main__":
    test_main_window()
