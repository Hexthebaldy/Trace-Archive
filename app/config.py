from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "trace-archive"
    mysql_dsn: str = "mysql+pymysql://root:root@127.0.0.1:3306/trace_archive"
    default_top_k: int = 5
    max_candidate_chunks: int = 500
    embedding_dim: int = 128
    api_token: str = "dev-token"


settings = Settings()
