from sqlalchemy.orm import Session
from models import User, Role, AccessLog, SessionLocal, Object, SubObject
from services import AuthService, ObjectService, AccessControlService
import datetime
from icecream import ic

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

    def add_access_log(self, user_id: int, action: str, success: bool):
        session = SessionLocal()
        access_log = AccessLog(user_id=user_id, action=action, timestamp=str(datetime.datetime.now()), success=success)
        session.add(access_log)
        session.commit()
        session.close()

    def get_user_by_username(self, username: str):
        session = SessionLocal()
        return session.query(User).filter(
            User.username == username
        ).first()

    def get_user_with_roles(self, user_id: int) -> tuple[User, list[str]]:
        """Получаем пользователя и его роли"""
        session = SessionLocal()
        user = session.query(User).get(user_id)
        roles = self.auth_service.get_user_roles(user_id)
        return user, roles

class ObjectController:
    def __init__(self):
        self.object_service = ObjectService()
        
    def get_objects(self) -> list[Object]:
        return self.object_service.get_all_objects()
    
    def get_subobjects(self, object_id: int) -> list[SubObject]:
        return self.object_service.get_subobjects(object_id)

class AccessController:
    def __init__(self):
        self.access_service = AccessControlService()
    
    def check_access(self, subobject_id: int, login: str, password: str) -> bool:
        return self.access_service.check_access(
            subobject_id,
            {'login': login, 'password': password}
        )
    
    def check_access_voice(self, subobject_id: int, voice_file: str) -> bool:
        return self.access_service.check_access_voice(
            subobject_id,
            voice_file
        )
    
    def check_access_qr(self, subobject_id: int, qr_file: str) -> bool:
        return self.access_service.check_access_qr(
            subobject_id,
            qr_file
        )

    def reset_alarm(self, subobject_id: int):
        self.access_service = AccessControlService()
        self.access_service.reset_alarm(subobject_id)