from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str
    db_user: str
    db_password: str
    db_name: str
    db_port: int = 5432
    db_host: str

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
