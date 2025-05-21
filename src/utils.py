from sqlalchemy.orm import Session
from src.models import User, Role, AccessLog, SessionLocal
import re


def init_db():
    # Создаем сессию
    session = SessionLocal()

    # Создаем начальные данные
    admin_role = Role(name="admin")
    user_role = Role(name="user")

    admin_user = User(
        username="admin",
        email="admin@example.com",
        password="adminpass",
        roles=[admin_role],
    )
    regular_user = User(
        username="user",
        email="user@example.com",
        password="userpass",
        roles=[user_role],
    )

    session.add(admin_role)
    session.add(user_role)
    session.add(admin_user)
    session.add(regular_user)

    # Сохраняем изменения
    session.commit()
    session.close()
