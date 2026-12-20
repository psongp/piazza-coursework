from datetime import datetime
from typing import Literal
from pydantic import AwareDatetime, field_validator
from pydantic import BaseModel, ConfigDict, EmailStr, Field

class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length = 1)

class UserResponse(BaseModel):
    id: int
    email: str

    model_config = ConfigDict(from_attributes=True)

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str


Topic = Literal["Politics", "Health", "Sport", "Tech"]


class PostCreate(BaseModel):
    title: str
    body: str
    topics: list[Topic] = Field(min_length=1)
    expires_at: AwareDatetime

    @field_validator("title", "body")
    @classmethod
    def validate_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Text cannot be empty")
        return value.strip()


class PostResponse(BaseModel):
    id: int
    author: str
    title: str
    body: str
    topics: list[Topic]
    created_at: datetime
    expires_at: datetime
    status: Literal["Live", "Expired"]
    like_count: int
    dislike_count: int
    comments: list[dict]

class ReactionCreate(BaseModel):
    value: Literal["like", "dislike"]


class ReactionResponse(BaseModel):
    like_count: int
    dislike_count: int


class CommentCreate(BaseModel):
    body: str

    @field_validator("body")
    @classmethod
    def validate_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Comment cannot be empty")
        return value.strip()


class CommentResponse(BaseModel):
    id: int
    author: str
    body: str
    created_at: datetime