#Работа с базой данных
from sqlalchemy.orm import Session
from app.models import Image, User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_username(self, username: str) -> User | None:
        # Ищем пользователя по username.
        return self.db.query(User).filter(User.username == username).first()

    def get_by_email(self, email: str) -> User | None:
        # Ищем пользователя по email.
        return self.db.query(User).filter(User.email == email).first()

    def create(self, username: str, email: str, hashed_password: str) -> User:
        # Создаём пользователя, сохраняем его в БД и возвращаем обновлённый объект.
        user = User(username=username, email=email, hashed_password=hashed_password)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user


class ImageRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, filename: str, filepath: str, user_id: int) -> Image:
        # Создаём запись об изображении в БД.
        image = Image(filename=filename, filepath=filepath, user_id=user_id)
        self.db.add(image)
        self.db.commit()
        self.db.refresh(image)
        return image

    def get_by_user(self, user_id: int) -> list[Image]:
        # Возвращаем изображения пользователя, начиная с самых новых.
        return self.db.query(Image).filter(Image.user_id == user_id).order_by(Image.created_at.desc()).all()

    def get_by_id(self, image_id: int) -> Image | None:
        # Ищем одно изображение по его id.
        return self.db.query(Image).filter(Image.id == image_id).first()

    def delete(self, image: Image) -> None:
        # Удаляем запись об изображении из БД.
        self.db.delete(image)
        self.db.commit()
