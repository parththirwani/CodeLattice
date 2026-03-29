from sqlmodel import SQLModel
from app.db.session import engine
from app.models.user import User
from app.models.refresh_token import RefreshToken

def create_db():
    SQLModel.metadata.create_all(engine)

if __name__ == "__main__":
    create_db()