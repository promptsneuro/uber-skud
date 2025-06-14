from sqlalchemy.orm import Session
from models import (
    User,
    Role,
    SessionLocal,
    AccessLog,
    UserRole,
    Object,
    SubObject,
    QRData,
)
from datetime import datetime, timedelta
from icecream import ic

import numpy as np
from scipy.spatial.distance import euclidean, cosine
from pydub import AudioSegment
import os

from PIL import Image
from pyzbar.pyzbar import decode


class AuthService:
    def __init__(self):
        self.session = SessionLocal()

    def register(self, username: str, email: str, password: str):
        existing_user = (
            self.session.query(User)
            .filter((User.username == username) | (User.email == email))
            .first()
        )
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
        access_log = AccessLog(
            user_id=user_id, action=action, timestamp=str(datetime.now())
        )
        self.session.add(access_log)
        self.session.commit()
        self.session.close()

    def get_user_roles(self, user_id: int) -> list[str]:
        """Получаем роли пользователя по его ID"""
        roles = (
            self.session.query(Role.name)
            .join(UserRole)
            .filter(UserRole.user_id == user_id)
            .all()
        )
        return [role[0] for role in roles]


class ObjectService:
    def __init__(self):
        self.session = SessionLocal()

    def get_all_objects(self) -> list[Object]:
        return self.session.query(Object).all()

    def get_subobjects(self, object_id: int) -> list[SubObject]:
        return (
            self.session.query(SubObject).filter(SubObject.object_id == object_id).all()
        )


class AccessControlService:
    def __init__(self):
        self.session = SessionLocal()

    def _create_access_log(
        self, subobject_id: int, action: str, success: bool = False
    ) -> AccessLog:
        subobj = self.session.query(SubObject).get(subobject_id)
        return AccessLog(
            user_id=0,
            object_id=subobj.object_id if subobj else 0,
            subobject_id=subobject_id,
            action=action,
            timestamp=datetime.now(),
            success=success,
        )

    def _handle_successful_access(
        self, subobj: SubObject, access_log: AccessLog, user_id: int
    ):
        subobj.current_attempts = 0
        access_log.success = True
        access_log.user_id = user_id
        self.session.add(access_log)
        subobj.is_open = True
        subobj.open_until = datetime.now() + timedelta(seconds=subobj.auto_close_time)
        self.session.commit()

    def _handle_failed_access(self, subobj: SubObject, access_log: AccessLog):
        subobj.current_attempts += 1
        if subobj.current_attempts >= subobj.max_attempts:
            subobj.alarm = True
            access_log.action = "alarm_activated"
        self.session.add(access_log)
        self.session.commit()

    def _check_alarm_and_log(self, subobj: SubObject, access_log: AccessLog) -> bool:
        if subobj.alarm:
            self.session.add(access_log)
            self.session.commit()
            return False
        return True

    def check_access(self, subobject_id: int, credentials: dict) -> bool:
        subobj = self.session.query(SubObject).get(subobject_id)
        if subobj.is_open:
            return False

        access_log = self._create_access_log(subobject_id, "access_attempt_password")
        if not self._check_alarm_and_log(subobj, access_log):
            return False

        user = (
            self.session.query(User)
            .filter(
                User.username == credentials["login"],
                User.password == credentials["password"],
            )
            .first()
        )

        if user:
            self._handle_successful_access(subobj, access_log, user.id)
            return True

        self._handle_failed_access(subobj, access_log)
        return False

    def check_access_voice(self, subobject_id: int, voice_file: str) -> bool:
        subobj = self.session.query(SubObject).get(subobject_id)
        if subobj.is_open:
            return False

        access_log = self._create_access_log(subobject_id, "access_attempt_voice")
        if not self._check_alarm_and_log(subobj, access_log):
            return False

        voice = self.compare_with_storage(voice_file, storage_folder="voices")
        if len(voice) == 1:
            self._handle_successful_access(subobj, access_log, int(voice[0][0]))
            return True

        self._handle_failed_access(subobj, access_log)
        return False

    def load_audio(self, filename):
        audio_segment = AudioSegment.from_file(filename, format="ogg")
        samples = np.array(audio_segment.get_array_of_samples())
        rate = audio_segment.frame_rate
        return rate, samples

    def compare_voices(self, file1, file2):
        rate1, data1 = self.load_audio(file1)
        rate2, data2 = self.load_audio(file2)

        if rate1 != rate2:
            raise ValueError("Определенные показатели двух аудиофайлов не совпадают.")

        # Убедимся, что массивы данных имеют одинаковую длину
        min_length = min(len(data1), len(data2))
        data1 = data1[:min_length]
        data2 = data2[:min_length]

        # Вычислить спектрограммы
        spectrogram1 = np.abs(np.fft.fft(data1))
        spectrogram2 = np.abs(np.fft.fft(data2))
        spectrogram1 = spectrogram1 / np.linalg.norm(spectrogram1)
        spectrogram2 = spectrogram2 / np.linalg.norm(spectrogram2)

        # Вычислить евклидовое расстояние между спектрограммами
        distance = cosine(spectrogram1, spectrogram2)
        return distance

    def compare_with_storage(
        self, selected_file: str, storage_folder: str = "voices", threshold: float = 0.4
    ):
        results = []
        for filename in os.listdir(storage_folder):
            if filename.endswith(".ogg"):
                file_path = os.path.join(storage_folder, filename)
                distance = self.compare_voices(selected_file, file_path)
                if distance <= threshold:
                    results.append(filename)
        return results

    def check_access_qr(self, subobject_id: int, qr_file: str) -> bool:
        subobj = self.session.query(SubObject).get(subobject_id)
        if subobj.is_open:
            return False

        access_log = self._create_access_log(subobject_id, "access_attempt_QR")
        if not self._check_alarm_and_log(subobj, access_log):
            return False

        scan_qr_data = self.scan_qr(qr_file)
        db_qr_data = None
        if scan_qr_data:
            db_qr_data = (
                self.session.query(QRData).filter(QRData.data == scan_qr_data).first()
            )

        if db_qr_data:
            self._handle_successful_access(subobj, access_log, db_qr_data.user_id)
            return True

        self._handle_failed_access(subobj, access_log)
        return False

    def scan_qr(self, qr_file_name: str):
        img = Image.open(qr_file_name)
        decoded_objects = decode(img)
        if decoded_objects:
            for obj in decoded_objects:
                return obj.data.decode("utf-8")
            else:
                return False

    def reset_alarm(self, subobject_id: int):
        subobj = self.session.query(SubObject).get(subobject_id)
        subobj.alarm = False
        subobj.current_attempts = 0
        self.session.commit()
