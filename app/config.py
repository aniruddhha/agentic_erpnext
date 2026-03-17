from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "ERPNext AI Simple DeepSeek"
    app_host: str = "127.0.0.1"
    app_port: int = 8000

    erp_base_url: str
    erp_api_key: str
    erp_api_secret: str

    deepseek_api_key: str
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


settings = Settings()
