# FastAPI Training Workspace

This repository contains multiple FastAPI training exercises:

1. A basic in-memory Books API
2. A validated Books API using Pydantic and path/query validation
3. A ToDo API with authentication, roles, and SQLAlchemy persistence

## Project Structure

- `books.py` - Beginner CRUD API with in-memory list data
- `books2.py` - Structured CRUD API with validation and status codes
- `ToDoApp/main.py` - Main entry point for the ToDo app
- `ToDoApp/routers/auth.py` - User creation and JWT token login
- `ToDoApp/routers/todo.py` - Authenticated user ToDo routes
- `ToDoApp/routers/admin.py` - Admin-only ToDo management routes
- `ToDoApp/routers/users.py` - User profile and password routes
- `ToDoApp/models.py` - SQLAlchemy models (`User`, `ToDo`)
- `ToDoApp/database.py` - SQLAlchemy engine/session configuration
- `ToDoApp/docker-compose-mysql.yml` - MySQL + phpMyAdmin services
- `ToDoApp/docker-compose-postgress.yml` - PostgreSQL + pgAdmin services

## Prerequisites

- Python 3.10+
- pip
- (Optional) Docker + Docker Compose for DB services

## Setup

```bash
cd /home/mdra270887/workspace/my_projects/fastapi
python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install fastapi uvicorn sqlalchemy pymysql passlib[bcrypt] python-jose python-multipart pydantic httpx scalar-fastapi
```

## Run Training App 1: books.py

```bash
cd /home/mdra270887/workspace/my_projects/fastapi
source .venv/bin/activate
uvicorn books:app --reload
```

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

Main routes:
- `GET /books`
- `GET /books/category`
- `GET /books/{book_title}`
- `GET /books/category/{category_name}`
- `GET /books/author/{author_name}`
- `GET /books/search/?query=...`
- `POST /books`
- `PUT /books/{book_title}`
- `DELETE /books/{book_title}`

## Run Training App 2: books2.py

```bash
cd /home/mdra270887/workspace/my_projects/fastapi
source .venv/bin/activate
uvicorn books2:app --reload --port 8001
```

- Swagger UI: http://127.0.0.1:8001/docs

Main routes:
- `GET /books`
- `GET /books/by_id/{book_id}`
- `GET /books/by_rating/?rating=...`
- `GET /books/by_published_date/?published_date=...`
- `POST /books/create_book`
- `PUT /books/update_book/{book_id}`
- `DELETE /books/delete_book/{book_id}`

## Run ToDo App (Auth + DB)

### 1) Start database service

If using MySQL (current default in `ToDoApp/database.py`):

```bash
cd /home/mdra270887/workspace/my_projects/fastapi/ToDoApp
docker compose -f docker-compose-mysql.yml up -d
```

If using PostgreSQL, first update DB URL in `ToDoApp/database.py`, then:

```bash
cd /home/mdra270887/workspace/my_projects/fastapi/ToDoApp
docker compose -f docker-compose-postgress.yml up -d
```

### 2) Run the API

```bash
cd /home/mdra270887/workspace/my_projects/fastapi/ToDoApp
source ../.venv/bin/activate
uvicorn main:app --reload
```

- Swagger UI: http://127.0.0.1:8000/docs
- Scalar docs: http://127.0.0.1:8000/scalar

### 3) Typical flow

1. Create user: `POST /auth/create_user`
2. Login: `POST /auth/token` (OAuth2 form fields: username, password)
3. Click Authorize in docs and paste: `Bearer <access_token>`
4. Access protected endpoints under `/todos`, `/user`, and `/admin`

## Auth and Role Notes

- JWT token contains `sub` (username), `id` (user id), and `role`
- `/admin/*` routes require role = `admin`
- `/todos/*` routes return only current user items (except admin router)

## Important Configuration Notes

- `ToDoApp/database.py` currently points to MySQL:
  - `mysql+pymysql://root:rootpass@localhost:3306/ToDoApp`
- In `docker-compose-mysql.yml`, the default database is `mydb`

If you use Docker defaults, either:
- change database URL to `.../mydb`, or
- change compose file to create `ToDoApp`

## Cleanup

Stop running containers:

```bash
cd /home/mdra270887/workspace/my_projects/fastapi/ToDoApp
docker compose -f docker-compose-mysql.yml down
docker compose -f docker-compose-postgress.yml down
```

## Training Ideas

- Add `requirements.txt`
- Move secrets and DB URL to `.env`
- Add Alembic migrations
- Add tests with `pytest` and `httpx`
- Add input validation for user registration fields
