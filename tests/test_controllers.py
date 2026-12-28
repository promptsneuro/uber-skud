import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.controllers import UserController, AccessLog
from src.models import User, Role, SessionLocal
from sqlalchemy.orm import Session

def test_user_controller():
    controller = UserController()

    # Регистрация пользователя
    user = controller.register_user('testuser', 'testuser@example.com', 'testpass')
    assert user is not None
    assert user.username == 'testuser'
    assert user.email == 'testuser@example.com'
    assert user.password == 'testpass'

    # Аутентификация пользователя
    authenticated_user = controller.authenticate_user('testuser', 'testpass')
    assert authenticated_user is not None
    assert authenticated_user.username == 'testuser'

    # Получение пользователя по ID
    user_id = authenticated_user.id
    retrieved_user = controller.get_user(user_id)
    assert retrieved_user is not None
    assert retrieved_user.username == 'testuser'

    # Добавление лога доступа
    controller.add_access_log(user_id, 'login')
    session = SessionLocal()
    access_log = session.query(AccessLog).filter(AccessLog.user_id == user_id).first()
    assert access_log is not None
    assert access_log.action == 'login'
    session.close()
