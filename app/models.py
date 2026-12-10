from pydantic import BaseModel


class ParticipantLogin(BaseModel):
    name: str
    personal_code: str


class ParticipantCreate(BaseModel):
    name: str
    personal_code: str


class ParticipantOut(BaseModel):
    id: int
    name: str
    has_drawn: bool


class DrawResponse(BaseModel):
    drawn_name: str


class StatusResponse(BaseModel):
    total: int
    drawn_count: int
    participants: list[ParticipantOut]


class AdminLogin(BaseModel):
    password: str


class TokenResponse(BaseModel):
    token: str
    participant_id: int
    name: str
    has_drawn: bool
    drawn_name: str | None = None
