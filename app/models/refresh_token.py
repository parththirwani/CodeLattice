from sqlmodel import SQLModel, Field
from datetime import datetime
import uuid

class RefreshToken(SQLModel, table=True):
    __tablename__ = "refresh_tokens"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    user_id: str = Field(foreign_key="users.id")
    token: str
    is_revoked: bool = False
    expires_at: datetime