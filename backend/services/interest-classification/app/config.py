from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    kafka_bootstrap_servers: str = "localhost:9092"
    service_name: str = "interest-classification"
    llm_provider: str = "mock"


settings = Settings()
