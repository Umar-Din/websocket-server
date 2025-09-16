from pydantic import BaseModel


class PublishRequest(BaseModel):
    resource: str
    payload: dict