from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # LLM
    anthropic_api_key: str

    # Azure TTS
    azure_tts_key: str
    azure_tts_region: str

    # OpenAI (DALL-E 3)
    openai_api_key: str

    # Supabase
    supabase_url: str
    supabase_service_key: str

    # Resend
    resend_api_key: str

    # GitHub
    github_token: str = ""

    # App
    app_env: str = "development"
    log_level: str = "INFO"


settings = Settings()
