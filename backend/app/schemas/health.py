from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    app_name: str
    environment: str
    openai_model: str
    version: str = "0.1.0-mvp"
