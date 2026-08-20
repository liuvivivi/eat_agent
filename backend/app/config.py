from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Eat Agent"

    # DeepSeek（兼容 OpenAI 协议）
    deepseek_api_key: str = ""
    deepseek_base_url: str = "https://api.deepseek.com"
    deepseek_model: str = "deepseek-chat"

    # 数据与安全
    database_url: str = "sqlite+aiosqlite:///./data/eat_agent.db"
    access_token: str = ""

    # 对话上下文窗口
    max_history_messages: int = 20


settings = Settings()
