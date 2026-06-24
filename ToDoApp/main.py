from fastapi import FastAPI
import models
from routers import auth, todo, admin, users
from database import engine
from scalar_fastapi import get_scalar_api_reference

app = FastAPI()

models.Base.metadata.create_all(bind=engine)

app.include_router(auth.auth)
app.include_router(admin.admin)
app.include_router(users.user)
app.include_router(todo.todo)

@app.get("/scalar", include_in_schema=False)
async def get_scalar_api():
    return get_scalar_api_reference(
        openapi_url=app.openapi_url,
        title="ToDo App API",
    )
