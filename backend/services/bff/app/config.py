from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    jwt_secret: str = "dev-secret-change-me"
    jwt_demo_username: str = "admin"
    jwt_demo_password: str = "admin"
    jwt_expire_minutes: int = 120

    projection_state_url: str = "http://localhost:8003"
    draft_generator_url: str = "http://localhost:8005"
    automation_service_url: str = "http://localhost:8006"
    gmail_integration_url: str = "http://localhost:8001"
    failure_management_url: str = "http://localhost:8007"
    interest_classification_url: str = "http://localhost:8002"


settings = Settings()
