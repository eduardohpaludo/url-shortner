from pydantic import BaseModel, HttpUrl

class URLCreate(BaseModel):
    target_url: HttpUrl

class URLResponse(BaseModel):
    short_code: str
    original_url: str
    access_count: int