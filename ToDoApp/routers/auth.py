from typing_extensions import Annotated
from pydantic import BaseModel
from sqlalchemy.orm import Session
from database import get_db
from models import User
from fastapi import APIRouter, Depends, HTTPException, status
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from jose import jwt
from datetime import datetime, timedelta, timezone


auth = APIRouter(
    prefix="/auth",
    tags=["auth"]
)

SECRET_KEY = "ecfc0815fb1baf6a43bc17a8db62f9a8786f83e4f02a66287776ee69a1ed9863"
ALGORITHM = "HS256"

bcrypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")


class createUserRequest(BaseModel):
    email: str 
    username: str 
    password: str
    first_name: str
    last_name: str
    role: str

    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "user@example.com",
                "username": "username",
                "password": "password",
                "first_name": "First",
                "last_name": "Last",
                "role": "user"
            }
        }
    }

class Token(BaseModel):
    access_token: str
    token_type: str


db_dependency = Annotated[Session, Depends(get_db)]

def authenticate_user(db: Session, username: str, password: str):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        return False
    if not bcrypt_context.verify(password, user.hashed_password):
        return False
    return user


def create_access_token(username: str, user_id: int , expires_delta: timedelta, role: str):
    to_encode = {"sub": username, "id": user_id, "role": role}
    expires = datetime.now(timezone.utc) + expires_delta
    to_encode.update({"exp": expires})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def get_current_user(token: Annotated[str, Depends(oauth2_scheme)], db: db_dependency):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        user_id: int = payload.get("id")
        role: str = payload.get("role")
        if username is None or user_id is None or role is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")
        return { 'username': username, 'id': user_id, 'role': role }
    except jwt.JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")

@auth.get("/users", status_code = status.HTTP_200_OK)
async def get_users(db: db_dependency):
    users = db.query(User).all()
    return users

@auth.post("/create_user", status_code = status.HTTP_201_CREATED)
async def create_user(db: db_dependency, 
                      create_user_request: createUserRequest):
    create_user_model = User(
        email=create_user_request.email, 
        username=create_user_request.username, 
        hashed_password=bcrypt_context.hash(create_user_request.password),
        first_name=create_user_request.first_name, 
        last_name=create_user_request.last_name,
        role=create_user_request.role
    )
    db.add(create_user_model)
    db.commit()
    db.refresh(create_user_model)
    return create_user_model

@auth.post("/token" , response_model=Token)
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()], db: db_dependency):
    user = authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Could not validate credentials")  
    access_token = create_access_token(username=form_data.username, user_id = user.id, expires_delta=timedelta(minutes=30), role=user.role)
    return {"access_token": access_token, "token_type": "bearer"}

