from sqlalchemy.orm import Session
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.models import User, Role, AccessLog, SessionLocal
from src.utils import init_db

def test_init_db():
    # Инициализируем базу данных
    init_db()

    # Создаем сессию
    session = SessionLocal()

    # Проверяем наличие начальных данных
    admin_user = session.query(User).filter(User.username == 'admin').first()
    assert admin_user is not None
    assert admin_user.email == 'admin@example.com'
    assert admin_user.password == 'adminpass'
    assert len(admin_user.roles) == 1
    assert admin_user.roles[0].name == 'admin'

    regular_user = session.query(User).filter(User.username == 'user').first()
    assert regular_user is not None
    assert regular_user.email == 'user@example.com'
    assert regular_user.password == 'userpass'
    assert len(regular_user.roles) == 1
    assert regular_user.roles[0].name == 'user'

    # Закрываем сессию
    session.close()
