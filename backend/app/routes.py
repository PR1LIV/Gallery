#Основные рабочие роуты
from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.security import get_current_user
from app.repositories import ImageRepository, UserRepository
from app.schemas import ImageRead, Token, UserCreate, UserLogin, UserRead
from app.services import AuthService, GalleryService

auth_router = APIRouter(prefix="/auth", tags=["auth"])
gallery_router = APIRouter(prefix="/gallery", tags=["gallery"])


# Собираем сервис авторизации с репозиторием пользователей на базе БД.
def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(UserRepository(db))


# Собираем сервис галереи с доступом к изображениям в базе.
def get_gallery_service(db: Session = Depends(get_db)) -> GalleryService:
    return GalleryService(ImageRepository(db))


# Роут регистрации нового пользователя.
@auth_router.post("/register", response_model=UserRead)
def register(payload: UserCreate, service: AuthService = Depends(get_auth_service)):
    user = service.register(payload)
    return user


# Роут входа: проверяет данные и возвращает токен.
@auth_router.post("/login", response_model=Token)
def login(payload: UserLogin, service: AuthService = Depends(get_auth_service)):
    token = service.login(payload)
    response = Token(access_token=token)
    return response


# Роут загрузки изображения для авторизованного пользователя.
@gallery_router.post("/upload", response_model=ImageRead)
def upload_image(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    service: GalleryService = Depends(get_gallery_service),
):
    user_id = current_user["user_id"]
    image = service.upload_image(file=file, user_id=user_id)
    return image


# Роут получения изображений текущего пользователя.
@gallery_router.get("/images", response_model=list[ImageRead])
def get_images(
    current_user: dict = Depends(get_current_user),
    service: GalleryService = Depends(get_gallery_service),
):
    user_id = current_user["user_id"]
    images = service.get_images(user_id=user_id)
    return images


# Роут удаления изображения, которое принадлежит текущему пользователю.
@gallery_router.delete("/images/{image_id}")
def delete_image(
    image_id: int,
    current_user: dict = Depends(get_current_user),
    service: GalleryService = Depends(get_gallery_service),
):
    user_id = current_user["user_id"]
    result = service.delete_image(image_id=image_id, user_id=user_id)
    return result
