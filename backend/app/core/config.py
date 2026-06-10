from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "FastAPI Gallery"
    database_url: str = "postgresql+psycopg2://gallery_user:gallery_password@localhost:5432/gallery_db"
    secret_key: str = "secretkey"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    upload_dir: str = "uploads"
    seq_url: str = "http://localhost:5341"

settings = Settings()
