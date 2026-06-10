from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.routes import auth_router, gallery_router
from app.core.config import settings
from app.core.database import Base, engine
from app.core.logging_config import setup_logging
from app import models


def create_upload_directory() -> None:
    #Создаём папку для файлов, если она ещё не существует.
    upload_dir = Path(settings.upload_dir)
    upload_dir.mkdir(parents=True, exist_ok=True)


#Настраиваем логирование и создаём таблицы при запуске приложения.
setup_logging()
Base.metadata.create_all(bind=engine)
create_upload_directory()

app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

#Открываем доступ к загруженным файлам и подключаем роуты API.
app.mount("/uploads", StaticFiles(directory=settings.upload_dir), name="uploads")
app.include_router(auth_router)
app.include_router(gallery_router)

#Проверка ответа от сервера
@app.get("/")
def root():
    return {"message": "FastAPI Gallery backend is running"}

