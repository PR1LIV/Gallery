#Бизнес логика
import logging
import shutil
from pathlib import Path
from uuid import uuid4
from fastapi import HTTPException, UploadFile, status
from app.core.config import settings
from app.core.security import create_access_token, hash_password, verify_password
from app.repositories import ImageRepository, UserRepository
from app.schemas import UserCreate, UserLogin

logger = logging.getLogger(__name__)

ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".webp"}


# Сервис с логикой регистрации и входа пользователя.
class AuthService:
    def __init__(self, user_repository: UserRepository):
        self.user_repository = user_repository

    def raise_username_exists(self, username: str) -> None:
        logger.warning("Registration failed: username already exists", extra={"username": username})
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")

    def raise_email_exists(self, email: str) -> None:
        logger.warning("Registration failed: email already exists", extra={"email": email})
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")

    def raise_invalid_credentials(self, username: str) -> None:
        logger.warning("User login failed", extra={"username": username})
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    def register(self, payload: UserCreate):
        username = payload.username
        email = payload.email
        password = payload.password

        # Не даём зарегистрировать пользователя с уже занятым username.
        existing_user = self.user_repository.get_by_username(username)
        if existing_user:
            self.raise_username_exists(username)

        # Не даём зарегистрировать пользователя с уже занятым email.
        existing_email = self.user_repository.get_by_email(email)
        if existing_email:
            self.raise_email_exists(email)

        # Перед сохранением хэшируем пароль.
        hashed_password = hash_password(password)
        user = self.user_repository.create(
            username=username,
            email=email,
            hashed_password=hashed_password,
        )
        logger.info("User registered", extra={"user_id": user.id, "username": user.username})
        return user

    def login(self, payload: UserLogin) -> str:
        username = payload.username
        password = payload.password
        user = self.user_repository.get_by_username(username)

        # Отклоняем вход, если пользователь не найден или пароль неверный.
        if not user:
            self.raise_invalid_credentials(username)

        password_ok = verify_password(password, user.hashed_password)
        if not password_ok:
            self.raise_invalid_credentials(username)

        # В токен записываем данные, которые понадобятся для защищённых запросов.
        token = create_access_token({"sub": user.username, "user_id": user.id})
        logger.info("User login success", extra={"user_id": user.id, "username": user.username})
        return token


# Сервис с логикой загрузки, чтения и удаления изображений.
class GalleryService:
    def __init__(self, image_repository: ImageRepository):
        self.image_repository = image_repository
        # Гарантируем, что папка для изображений существует.
        Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)

    def build_disk_path(self, filename: str) -> Path:
        return Path(settings.upload_dir) / filename

    def upload_image(self, file: UploadFile, user_id: int):
        filename = file.filename or ""
        extension = Path(filename).suffix.lower()

        # Разрешаем загружать только файлы с нужными расширениями.
        if extension not in ALLOWED_EXTENSIONS:
            logger.warning(
                "Image upload failed: invalid extension",
                extra={"filename": filename, "user_id": user_id},
            )
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only image files are allowed")

        # Генерируем уникальное имя файла для хранения на диске.
        safe_name = f"{uuid4().hex}{extension}"
        file_path = self.build_disk_path(safe_name)

        # Сохраняем содержимое загруженного файла в папку uploads.
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Храним в базе путь к файлу и владельца изображения.
        db_filename = filename or safe_name
        db_filepath = f"/uploads/{safe_name}"
        image = self.image_repository.create(
            filename=db_filename,
            filepath=db_filepath,
            user_id=user_id,
        )
        logger.info("Image uploaded: %s", image.filename)
        return image

    def get_images(self, user_id: int):
        logger.info("Images requested", extra={"user_id": user_id})
        return self.image_repository.get_by_user(user_id)

    def delete_image(self, image_id: int, user_id: int) -> dict:
        image = self.image_repository.get_by_id(image_id)

        # Возвращаем 404, если изображения с таким id нет.
        if not image:
            logger.warning("Image delete failed: not found", extra={"image_id": image_id, "user_id": user_id})
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Image not found")

        # Запрещаем удалять чужие изображения.
        if image.user_id != user_id:
            logger.warning("Access denied while deleting image", extra={"image_id": image_id, "user_id": user_id})
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")

        # Удаляем файл с диска, если он существует.
        filename = image.filepath.removeprefix("/uploads/")
        disk_path = self.build_disk_path(filename)
        if disk_path.exists():
            disk_path.unlink()

        # После удаления файла удаляем и запись из базы.
        self.image_repository.delete(image)
        logger.info("Image deleted", extra={"image_id": image_id, "user_id": user_id})

        message = {"message": "Image deleted"}
        return message
