from pydantic import BaseModel

class SessionResponse(BaseModel):
    message: str
    session_id: str
    filename: str
