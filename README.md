# Productivity App — Journal API

A secure, RESTful Flask backend for a personal journaling productivity tool.  
Users can register, log in, and manage their own private journal entries.  
All data is user-scoped — no user can view or modify another user's entries.

---

## Tech Stack

| Layer        | Technology                                  |
|--------------|---------------------------------------------|
| Framework    | Flask 3.0 + Flask-RESTful                   |
| Database     | SQLite (via SQLAlchemy 2.0 + Flask-Migrate) |
| Auth         | JWT (Flask-JWT-Extended)                    |
| Passwords    | bcrypt (Flask-Bcrypt)                       |
| Seed data    | Faker                                       |

---

## Project Structure

```
productivity-app/
├── app.py              # Application factory and entry point
├── config.py           # Configuration loaded from .env
├── models.py           # SQLAlchemy ORM models (User, JournalEntry)
├── seed.py             # Database seeder
├── routes/
│   ├── __init__.py
│   ├── auth_routes.py  # /auth endpoints
│   └── entry_routes.py # /entries endpoints
├── migrations/         # Flask-Migrate / Alembic migration files
├── .env                # Environment variables (do NOT commit this)
├── .gitignore
├── Pipfile
└── README.md
```

---

## Installation

### Prerequisites
- Python 3.10+ (tested on 3.13)
- pip (or pipenv if preferred)

### 1. Clone the repo

```bash
git clone git@github.com:EastonHans/Productivity-App.git
cd Productivity-App
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install flask flask-sqlalchemy flask-migrate flask-restful flask-bcrypt \
            flask-jwt-extended sqlalchemy alembic python-dotenv faker
```

Or with pipenv:

```bash
pipenv install
pipenv shell
```

### 4. Configure environment variables

Copy `.env` and update the secret keys before running:

```
FLASK_APP=app.py
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-here
DATABASE_URL=sqlite:///productivity.db
```

### 5. Apply database migrations

```bash
flask db upgrade
```

### 6. Seed the database (optional)

Populates 3 users and 15 sample journal entries:

```bash
python seed.py
```

Seeded test accounts (password for all: `password123`):
- `alice@example.com`
- `bob@example.com`
- _(one randomly generated user)_

---

## Running the App

```bash
flask run
```

The API will be available at `http://127.0.0.1:5000`.

---

## API Endpoints

### Auth — `/auth`

| Method | Endpoint         | Auth required | Description                                      |
|--------|------------------|---------------|--------------------------------------------------|
| POST   | `/auth/register` | No            | Create a new account; returns user + JWT token   |
| POST   | `/auth/login`    | No            | Log in with email + password; returns JWT token  |
| GET    | `/auth/me`       | Yes (JWT)     | Return the current user's profile                |
| DELETE | `/auth/logout`   | Yes (JWT)     | Confirm logout (client must discard the token)   |

#### Register — `POST /auth/register`

Request body:
```json
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "securepassword"
}
```

Response `201`:
```json
{
  "user": { "id": 1, "username": "alice", "email": "alice@example.com", "created_at": "..." },
  "access_token": "<jwt>"
}
```

#### Login — `POST /auth/login`

Request body:
```json
{
  "email": "alice@example.com",
  "password": "securepassword"
}
```

Response `200`:
```json
{
  "user": { ... },
  "access_token": "<jwt>"
}
```

All subsequent requests to protected endpoints require the header:
```
Authorization: Bearer <access_token>
```

---

### Journal Entries — `/entries`

All entry endpoints require a valid JWT.  
Every query is automatically scoped to the authenticated user.

| Method | Endpoint              | Description                                         |
|--------|-----------------------|-----------------------------------------------------|
| GET    | `/entries`            | List all entries (paginated, newest first)          |
| POST   | `/entries`            | Create a new entry                                  |
| GET    | `/entries/<id>`       | Fetch a single entry by ID                          |
| PATCH  | `/entries/<id>`       | Partially update an entry (title, content, mood)    |
| DELETE | `/entries/<id>`       | Permanently delete an entry                         |

#### GET `/entries` — Paginated list

Query parameters:
- `page` (integer, default `1`) — page number
- `per_page` (integer, default `10`, max `50`) — items per page

Response `200`:
```json
{
  "entries": [ { "id": 1, "title": "...", "content": "...", "mood": "calm", "created_at": "...", "updated_at": "...", "user_id": 1 } ],
  "total": 7,
  "page": 1,
  "per_page": 10,
  "pages": 1
}
```

#### POST `/entries` — Create entry

Request body:
```json
{
  "title": "Morning thoughts",
  "content": "Today I reflected on ...",
  "mood": "grateful"
}
```

`mood` is optional. Response `201` contains the created entry.

#### PATCH `/entries/<id>` — Update entry

Send only the fields you want to change:
```json
{
  "mood": "calm"
}
```

Response `200` contains the updated entry.

#### DELETE `/entries/<id>`

Response `200`:
```json
{ "message": "Entry 5 deleted successfully." }
```

---

## Security Notes

- Passwords are hashed with **bcrypt** and never stored in plain text.
- JWTs are signed with a secret key; tokens expire after **1 hour**.
- Every entry read/write/delete checks that `entry.user_id == current_user_id`; mismatches return **403 Forbidden**.
- Unauthenticated requests to protected routes return **401 Unauthorized**.
- Error messages for login are intentionally vague to prevent user enumeration.

---

## HTTP Status Codes Reference

| Code | Meaning                                  |
|------|------------------------------------------|
| 200  | OK                                       |
| 201  | Created                                  |
| 400  | Bad Request (missing / invalid fields)   |
| 401  | Unauthorized (missing or invalid JWT)    |
| 403  | Forbidden (authenticated but not owner)  |
| 404  | Not Found                                |
