from pydantic import BaseModel, Field, field_validator, EmailStr, ValidationError
from typing import Optional
import datetime


# Pydantic модели
# Модель конфига
class AppConfig(BaseModel):
    gui_theme: str = "dark"

    @field_validator("gui_theme")
    @classmethod
    def validate_theme(cls, value):
        if value.lower() not in {"light", "dark"}:
            raise ValueError(
                "Неверная тема. Доступны следующие виды тем: dark (тёмная) и light (светлая)"
            )
        return value.lower()


class LoginFormData(BaseModel):
    username: str = Field(
        ..., min_length=3, max_length=50
    )  # , pattern=r"^[a-zA-Z0-9_]+$"
    password: str = Field(..., min_length=8)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 8:
            raise ValueError("Минимальная длина пароля - 8 символов")
        if not any(c.isupper() for c in v):
            raise ValueError("Пароль должен содержать заглавные буквы")
        if not any(c.islower() for c in v):
            raise ValueError("Пароль должен содержать строчные буквы")
        if not any(c.isdigit() for c in v):
            raise ValueError("Пароль должен содержать цифры")
        if not any(c in "!@#$%^&*()_+-=[]{}|;:'\",./<>?`~" for c in v):
            raise ValueError("Пароль должен содержать спецсимволы")
        return v


class RegisterFormData(LoginFormData):
    email: EmailStr
    password_confirm: str

    @field_validator("password_confirm")
    @classmethod
    def passwords_match(cls, v: str, values) -> str:
        if "password" in values.data and v != values.data["password"]:
            raise ValueError("Пароли не совпадают")
        return v


class UserData(BaseModel):
    user_id: int = Field(..., description="ID пользователя")


class SubObjectData(BaseModel):
    id: int = Field(..., description="ID подъекта")
    is_open: bool = Field(..., description="Статус открытия подъекта")
    open_until: datetime.datetime = Field(
        ..., description="Время до которого подъект открыт"
    )
    auto_close_time: int = Field(
        ..., description="Время автоматического закрытия в секундах"
    )
    name: str = Field(..., description="Название подъекта")
    current_attempts: int = Field(..., description="Текущее количество попыток")
    max_attempts: int = Field(..., description="Максимальное количество попыток")
    alarm: bool = Field(..., description="Статус тревоги")

    @field_validator("auto_close_time")
    @classmethod
    def auto_close_time_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError(
                "Время для автозакрытия подобъекта должно быть положительным числом"
            )
        return v

    @field_validator("current_attempts")
    @classmethod
    def current_attempts_must_be_non_negative(cls, v):
        if v < 0:
            raise ValueError("Число текущих попыток должно быть неотрицательным числом")
        return v

    @field_validator("max_attempts")
    @classmethod
    def max_attempts_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError(
                "Максимальное количество попыток должно быть положительным числом"
            )
        return v
