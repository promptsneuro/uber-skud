import sys
import configparser
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from icecream import ic
from pydantic import ValidationError

from views import AuthWindow, MainWindow, LIGHT_THEME, DARK_THEME, show_error
from schemas import AppConfig

# Менеджер конфигурации
class ConfigManager:
    def __init__(self):
        self.config_path = Path("config.ini")
        self.config = self._load_config()

    def _load_config(self) -> AppConfig:
        config_parser = configparser.ConfigParser()
        
        try:
            if not self.config_path.exists():
                self._create_default_config()
                
            config_parser.read(self.config_path)
            theme = config_parser.get("DEFAULT", "gui_theme", fallback="dark")
            return AppConfig(gui_theme=theme)
            
        except (configparser.Error, ValidationError) as e:
            show_error(message = f"Ошибка загрузки конфигурации: {e}", title = "Ошибка Конфигурации")
            return AppConfig()

    def _create_default_config(self):
        config_parser = configparser.ConfigParser()
        config_parser["DEFAULT"] = {"gui_theme": "dark"}
        with open(self.config_path, "w") as f:
            config_parser.write(f)

    def get_theme_stylesheet(self):
        if self.config.gui_theme == "dark":
            return DARK_THEME
        return LIGHT_THEME

class AppManager:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.config = ConfigManager()
        
        # Применяем тему перед созданием окон
        self.app.setStyleSheet(self.config.get_theme_stylesheet())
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