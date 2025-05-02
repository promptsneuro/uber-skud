from sqlalchemy.orm import Session
from models import User, Role, AccessLog, SessionLocal
from services import AuthService
import datetime

class UserController:
    def __init__(self):
        self.auth_service = AuthService()

    def register_user(self, username: str, email: str, password: str):
        return self.auth_service.register(username, email, password)

    def authenticate_user(self, username: str, password: str):
        return self.auth_service.authenticate(username, password)

    def get_user(self, user_id: int):
        session = SessionLocal()
        user = session.query(User).filter(User.id == user_id).first()
        session.close()
        return user

    def add_access_log(self, user_id: int, action: str):
        session = SessionLocal()
        access_log = AccessLog(user_id=user_id, action=action, timestamp=str(datetime.datetime.now()))
        session.add(access_log)
        session.commit()
        session.close()

    def get_user_by_username(self, username: str):
        return self.session.query(User).filter(
            User.username == username
        ).first()

    def get_user_with_roles(self, user_id: int) -> tuple[User, list[str]]:
        """Получаем пользователя и его роли"""
        session = SessionLocal()
        user = session.query(User).get(user_id)
        roles = self.auth_service.get_user_roles(user_id)
        return user, roles