from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql://postgres:akash@localhost:5432/data_db"
    secret_key: str = "change-this-to-a-long-random-string-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    upload_dir: str = "uploads/products"

    class Config:
        env_file = ".env"


settings = Settings()