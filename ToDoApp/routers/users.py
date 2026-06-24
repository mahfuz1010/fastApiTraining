from fastapi import Depends, APIRouter, HTTPException, status
from typing import Annotated
from sqlalchemy.orm import Session
from models import User
from passlib.context import CryptContext
from database import get_db
from .auth import get_current_user

user = APIRouter(
    prefix="/user",
    tags=["user"]
)

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]
bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

@user.get("/user/")
async def get_user_data(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication failed")
    user_model = db.query(User).filter(User.id == user.get('id')).first()
    if user_model is not None:
        return user_model
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")


@user.put("/user/change_password", status_code = status.HTTP_200_OK)
async def change_password(user: user_dependency, db: db_dependency, old_password: str, new_password: str):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication failed")
    user_model = db.query(User).filter(User.id == user.get('id')).first()
    if user_model is not None:
        if not bcrypt_context.verify(old_password, user_model.hashed_password):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Old password is incorrect")
        user_model.hashed_password = bcrypt_context.hash(new_password)
        db.commit()
        db.refresh(user_model)
        return {"message": "Password updated successfully"}
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")