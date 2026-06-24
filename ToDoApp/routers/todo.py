from fastapi import Depends, APIRouter, HTTPException, status, Path, Query
from typing import Annotated
from sqlalchemy.orm import Session
from models import ToDo
from database import get_db
from pydantic import BaseModel, Field
from .auth import get_current_user

todo = APIRouter(
    prefix="/todos",
    tags=["todos"]
)

class ToDoCreate(BaseModel):
    title: str = Field(..., min_length=3, example="Buy groceries")
    description: str = Field(..., min_length=3, max_length=100, example="Milk, Bread, Eggs, Butter")
    priority: int = Field(..., ge=1, le=5, example=1)
    completed: bool = False 

    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "Buy groceries",
                "description": "Milk, Bread, Eggs, Butter",
                "priority": 1,
                "completed": False
            }
        }
    }

db_dependency = Annotated[Session, Depends(get_db)]
user_dependency = Annotated[dict, Depends(get_current_user)]

@todo.get("/")
async def read_all_todos(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication failed")
    return db.query(ToDo).filter(ToDo.owner_id == user.get('id')).all()

@todo.get("/todos/{todo_id}", status_code = status.HTTP_200_OK)
async def read_todo(user: user_dependency, db: db_dependency, todo_id: int = Path(..., title="The ID of the ToDo to retrieve", gt=0)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication failed")
    todo_model = db.query(ToDo).filter(ToDo.id == todo_id, ToDo.owner_id == user.get('id')).first()
    if todo_model is not None:
        return todo_model
    raise HTTPException(status_code=404, detail="ToDo not found")

@todo.post("/todos/create_todo", status_code = status.HTTP_201_CREATED)
async def create_todo(user: user_dependency, db: db_dependency, todo_item: ToDoCreate):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication failed")
    todo_model = ToDo(**todo_item.model_dump(), owner_id = user['id'])
    db.add(todo_model)
    db.commit()
    db.refresh(todo_model)
    return todo_model

@todo.delete("/todos/delete_todo/{todo_id}", status_code = status.HTTP_200_OK)
async def delete_todo(user: user_dependency, db: db_dependency, todo_id: int = Path(..., title="The ID of the ToDo to delete", gt=0)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication failed")
    todo_model = db.query(ToDo).filter(ToDo.id == todo_id, ToDo.owner_id == user.get('id')).first()
    if todo_model is not None:
        db.delete(todo_model)
        db.commit()
        return {"message": "ToDo deleted successfully"}
    raise HTTPException(status_code=404, detail="ToDo not found")

@todo.put("/todos/update_todo/{todo_id}", status_code = status.HTTP_200_OK)
async def update_todo(user: user_dependency, db: db_dependency, todo_id: int = Path(..., title="The ID of the ToDo to update", gt=0), todo_item: ToDoCreate = ...):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication failed")
    todo_model = db.query(ToDo).filter(ToDo.id == todo_id, ToDo.owner_id == user.get('id')).first()
    if todo_model is not None:
        todo_model.title = todo_item.title
        todo_model.description = todo_item.description
        todo_model.priority = todo_item.priority
        todo_model.completed = todo_item.completed
        db.commit()
        db.refresh(todo_model)
        return todo_model
    raise HTTPException(status_code=404, detail="ToDo not found")

@todo.get("/todos/by_priority/", status_code = status.HTTP_200_OK)
async def read_todos_by_priority(user: user_dependency, db: db_dependency, priority: int = Query(..., title="The priority of the ToDos to retrieve", ge=1, le=5)):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication failed")
    todos = db.query(ToDo).filter(ToDo.priority == priority, ToDo.owner_id == user.get('id')).all()
    if not todos:
        raise HTTPException(status_code=404, detail="No ToDos found with the given priority")
    return todos

@todo.get("/todos/completed/", status_code = status.HTTP_200_OK)
async def read_completed_todos(user: user_dependency, db: db_dependency):
    if user is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication failed")
    todos = db.query(ToDo).filter(ToDo.completed == True, ToDo.owner_id == user.get('id')).all()
    if not todos:
        raise HTTPException(status_code=404, detail="No completed ToDos found")
    return todos