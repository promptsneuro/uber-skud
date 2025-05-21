from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    CheckConstraint,
    DateTime,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker, Mapped, mapped_column

Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    roles = relationship("Role", secondary="user_roles")
    logs = relationship("AccessLog", back_populates="user")
    qr_data: Mapped[list["QRData"]] = relationship("QRData", back_populates="user")


class Role(Base):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)


class UserRole(Base):
    __tablename__ = "user_roles"
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    role_id = Column(Integer, ForeignKey("roles.id"), primary_key=True)


class AccessLog(Base):
    __tablename__ = "access_logs"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    object_id = Column(Integer, ForeignKey("objects.id"), default=0)
    subobject_id = Column(Integer, ForeignKey("subobjects.id"), default=0)  # Новое поле
    action = Column(String, nullable=False)
    timestamp = Column(String, nullable=False)
    success = Column(Boolean, default=False)  # Добавляем статус
    user = relationship("User", back_populates="logs")
    object = relationship("Object")
    subobject = relationship("SubObject")


class Object(Base):
    __tablename__ = "objects"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    description: Mapped[str] = mapped_column(String(500))


class SubObject(Base):
    __tablename__ = "subobjects"
    __table_args__ = (
        CheckConstraint("max_attempts >= 0", name="check_max_attempts_positive"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    object_id: Mapped[int] = mapped_column(ForeignKey("objects.id"))
    max_attempts: Mapped[int] = mapped_column(default=3)
    current_attempts: Mapped[int] = mapped_column(default=0)
    alarm: Mapped[bool] = mapped_column(default=False)
    auto_close_time = Column(Integer, default=300)  # 5 минут в секундах
    is_open = Column(Boolean, default=False)
    open_until = Column(DateTime)


class QRData(Base):
    __tablename__ = "qr_data"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    data = Column(String, nullable=False)
    user = relationship("User", back_populates="qr_data")


# Создаем движок и сессию
engine = create_engine("sqlite:///access_control.db")
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Создаем таблицы
Base.metadata.create_all(bind=engine)
