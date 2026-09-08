from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # LLM
    anthropic_api_key: str = ""

    # Azure TTS
    azure_tts_key: str = ""
    azure_tts_region: str = "eastus"

    # OpenAI (DALL-E 3)
    openai_api_key: str = ""

    # Supabase
    supabase_url: str = ""
    supabase_service_key: str = ""

    # Resend
    resend_api_key: str = ""
    resend_from: str = "The Context Window <newsletter@thecontextwindow.ai>"
    resend_reply_to: str = "hello@thecontextwindow.ai"

    # GitHub
    github_token: str = ""

    # App
    app_env: str = "development"
    log_level: str = "INFO"
    public_base_url: str = "http://localhost:3000"
    api_base_url: str = "http://localhost:8000"
    data_dir: str = "data"
    allow_demo_mode: bool = True
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    admin_token: str = ""
    seed_on_empty: bool = True

    @property
    def has_anthropic(self) -> bool:
        return bool(self.anthropic_api_key)

    @property
    def has_azure_tts(self) -> bool:
        return bool(self.azure_tts_key)

    @property
    def has_openai(self) -> bool:
        return bool(self.openai_api_key)

    @property
    def has_supabase(self) -> bool:
        return bool(self.supabase_url and self.supabase_service_key)

    @property
    def has_resend(self) -> bool:
        return bool(self.resend_api_key)

    @property
    def origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    def capabilities(self) -> dict[str, bool]:
        return {
            "anthropic": self.has_anthropic,
            "azure_tts": self.has_azure_tts,
            "openai": self.has_openai,
            "supabase": self.has_supabase,
            "resend": self.has_resend,
            "github": bool(self.github_token),
            "demo_mode": self.allow_demo_mode,
        }


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
