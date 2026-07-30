from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "postgresql+psycopg://revreply:revreply@localhost:5432/failure_management"
    kafka_bootstrap_servers: str = "localhost:9092"
    service_name: str = "failure-management"


settings = Settings()
