from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', env_file_encoding='utf-8', extra='ignore')

    BOT_TOKEN: SecretStr
    POSTGRES_URL: str
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # YouTube
    YOUTUBE_API_KEY: SecretStr
    
    # Twitch
    TWITCH_CLIENT_ID: SecretStr
    TWITCH_CLIENT_SECRET: SecretStr
    
    # Optional
    PAYMENT_PROVIDER_TOKEN: SecretStr | None = None
    MAX_FREE_SUBSCRIPTIONS: int = 5

settings = Settings()
