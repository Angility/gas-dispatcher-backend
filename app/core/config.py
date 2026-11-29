from urllib.parse import quote_plus

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str
    DB_ECHO: bool = False

    REDIS_HOST: str
    REDIS_PORT: int

    @property
    def async_database_url(self) -> str:
        """Динамически собирает строку подключения для асинхронного движка SQLAlchemy.

        Использует quote_plus для экранирования специальных символов в пароле.
        """
        # Экранируем специальные символы в пароле (например, @, :, /)
        safe_password = quote_plus(self.DB_PASSWORD)
        safe_user = quote_plus(self.DB_USER)

        return (
            f"postgresql+asyncpg://"
            f"{safe_user}:{safe_password}@"
            f"{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    @property
    def redis_url(self) -> str:
        """Строка подключения к Redis (понадобится для Celery)."""
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )


# Создаем экземпляр настроек для импорта в другие модули проекта
settings = Settings()  # type: ignore[call-arg]
