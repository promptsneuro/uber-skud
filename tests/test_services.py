from src.services import AuthService
from src.models import User, SessionLocal, AccessLog
from sqlalchemy.orm import Session

def test_auth_service():
    service = AuthService()

    # Регистрация пользователя
    user = service.register('testuser', 'testuser@example.com', 'testpass')
    assert user is not None
    assert user.username == 'testuser'
    assert user.email == 'testuser@example.com'
    assert user.password == 'testpass'

    # Аутентификация пользователя
    authenticated_user = service.authenticate('testuser', 'testpass')
    assert authenticated_user is not None
    assert authenticated_user.username == 'testuser'

    # Добавление лога доступа
    service.add_access_log(authenticated_user.id, 'login')
    session = SessionLocal()
    access_log = session.query(AccessLog).filter(AccessLog.user_id == authenticated_user.id).first()
    assert access_log is not None
    assert access_log.action == 'login'
    session.close()
