from sqlalchemy.orm import Session
from models import User, Role, SessionLocal ,AccessLog, UserRole, Object, SubObject
from datetime import datetime, timedelta

class AuthService:
    def __init__(self):
        self.session = SessionLocal()

    def register(self, username: str, email: str, password: str):
        existing_user = self.session.query(User).filter(
                (User.username == username) | (User.email == email)
            ).first()
        if existing_user:
            return False
        user = User(username=username, email=email, password=password)
        self.session.add(user)
        self.session.commit()
        self.session.close()
        return user

    def authenticate(self, username: str, password: str):
        user = self.session.query(User).filter(User.username == username).first()
        if user and user.password == password:
            return user
        return None

    def add_access_log(self, user_id: int, action: str):
        access_log = AccessLog(user_id=user_id, action=action, timestamp=str(datetime.now()))
        self.session.add(access_log)
        self.session.commit()
        self.session.close()
        
    def get_user_roles(self, user_id: int):
        return self.session.query(UserRole).filter_by(user_id=user_id).all()

    def get_user_roles(self, user_id: int) -> list[str]:
        """Получаем роли пользователя по его ID"""
        roles = self.session.query(Role.name).join(UserRole).filter(
            UserRole.user_id == user_id
        ).all()
        return [role[0] for role in roles]

class ObjectService:
    def __init__(self):
        self.session = SessionLocal()

    def get_all_objects(self) -> list[Object]:
        return self.session.query(Object).all()
    
    def get_subobjects(self, object_id: int) -> list[SubObject]:
        return self.session.query(SubObject).filter(
            SubObject.object_id == object_id
        ).all()

class AccessControlService:
    def __init__(self):
        self.session = SessionLocal()

    def check_access(self, subobject_id: int, credentials: dict) -> bool:
        subobj = self.session.query(SubObject).get(subobject_id)

        if subobj.is_open:
            return False

        access_log = AccessLog(
            user_id=0,
            object_id=subobj.object_id if subobj else 0,
            subobject_id=subobject_id,
            action="access_attempt",
            timestamp=datetime.now(),
            success=False
        )

        if subobj.alarm:
            self.session.add(access_log)
            self.session.commit()
            return False
            
        user = self.session.query(User).filter(
            User.username == credentials['login'],
            User.password == credentials['password']
        ).first()
        
        if user:
            subobj.current_attempts = 0
            access_log.success = True
            access_log.user_id = user.id
            self.session.add(access_log)
            subobj.is_open = True
            subobj.open_until = datetime.now() + timedelta(seconds=subobj.auto_close_time)
            self.session.commit()
            return True
        
        subobj.current_attempts += 1
        if subobj.current_attempts >= subobj.max_attempts:
            subobj.alarm = True
            access_log.action = "alarm_activated"
        self.session.add(access_log)
        self.session.commit()
        return False

    def reset_alarm(self, subobject_id: int):
        subobj = self.session.query(SubObject).get(subobject_id)
        subobj.alarm = False
        subobj.current_attempts = 0
        self.session.commit()