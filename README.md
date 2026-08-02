# Productivity App - Journal API

A Flask backend for a personal journaling app. Users can sign up, log in, and write journal entries that only they can see. Nobody can read, edit, or delete another person's entries.

---

## Tech Stack

| Layer     | Technology                                  |
|-----------|---------------------------------------------|
| Framework | Flask 3.0 + Flask-RESTful                   |
| Database  | SQLite via SQLAlchemy 2.0 + Flask-Migrate   |
| Auth      | JWT via Flask-JWT-Extended                  |
| Passwords | bcrypt via Flask-Bcrypt                     |
| Seed data | Faker                                       |

---

## Project Structure

```
productivity-app/
├── app.py              # app factory, extension setup, blueprint registration
├── config.py           # config pulled from .env
├── models.py           # User and JournalEntry models
├── seed.py             # populates the database with test data
├── routes/
│   ├── __init__.py
│   ├── auth_routes.py  # /auth endpoints
│   └── entry_routes.py # /entries endpoints
├── migrations/         # Alembic migration files
├── .env                # your local env vars (do NOT commit this)
├── .env.example        # template for .env
├── .gitignore
├── Pipfile
├── requirements.txt
└── README.md
```

---

## Installation

**Requirements:** Python 3.10 or newer (tested on 3.13)

### 1. Clone the repo

```bash
git clone git@github.com:EastonHans/Productivity-App.git
cd Productivity-App
```

### 2. Create a virtual environment

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Or with pipenv:

```bash
pipenv install
pipenv shell
```

### 4. Set up environment variables

Copy the example file and fill in your values:

```bash
cp .env.example .env
```

Your `.env` should look like this:

```
FLASK_APP=app.py
FLASK_ENV=development
FLASK_DEBUG=1
SECRET_KEY=pick-something-random
JWT_SECRET_KEY=pick-something-different-and-random
DATABASE_URL=sqlite:///productivity.db
```

### 5. Run the migrations

```bash
flask db upgrade
```

### 6. Seed the database (optional but useful for testing)

```bash
python seed.py
```

This creates 3 users and 15 journal entries. All passwords are `password123`.

Test accounts:
- `alice@example.com`
- `bob@example.com`
- one randomly generated account

---

## Running the App

```bash
flask run
```

API runs at `http://127.0.0.1:5000`.

---

## API Endpoints

### Auth - `/auth`

| Method | Endpoint         | Auth? | What it does                              |
|--------|------------------|-------|-------------------------------------------|
| POST   | `/auth/register` | No    | Create an account, get back a JWT token   |
| POST   | `/auth/login`    | No    | Log in, get back a JWT token              |
| GET    | `/auth/me`       | Yes   | Get the logged-in user's profile          |
| DELETE | `/auth/logout`   | Yes   | Confirm logout (client discards the token)|

#### Register - `POST /auth/register`

```json
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "securepassword"
}
```

Returns `201`:
```json
{
  "user": { "id": 1, "username": "alice", "email": "alice@example.com", "created_at": "..." },
  "access_token": "<jwt>"
}
```

#### Login - `POST /auth/login`

```json
{
  "email": "alice@example.com",
  "password": "securepassword"
}
```

Returns `200`:
```json
{
  "user": { ... },
  "access_token": "<jwt>"
}
```

Once you have a token, include it in all protected requests:

```
Authorization: Bearer <access_token>
```

---

### Journal Entries - `/entries`

All of these require a valid JWT. Queries are automatically filtered to the logged-in user's entries only.

| Method | Endpoint          | What it does                                      |
|--------|-------------------|---------------------------------------------------|
| GET    | `/entries`        | Get all your entries, paginated, newest first     |
| POST   | `/entries`        | Create a new entry                                |
| GET    | `/entries/<id>`   | Get a single entry                                |
| PATCH  | `/entries/<id>`   | Update an entry (any combination of fields)       |
| DELETE | `/entries/<id>`   | Delete an entry                                   |

#### GET `/entries` - list with pagination

Query params:
- `page` - which page to return (default: `1`)
- `per_page` - how many per page, max 50 (default: `10`)

```json
{
  "entries": [
    { "id": 1, "title": "...", "content": "...", "mood": "calm", "created_at": "...", "updated_at": "...", "user_id": 1 }
  ],
  "total": 7,
  "page": 1,
  "per_page": 10,
  "pages": 1
}
```

#### POST `/entries` - create

```json
{
  "title": "Morning thoughts",
  "content": "Today I reflected on ...",
  "mood": "grateful"
}
```

`mood` is optional. Returns `201` with the new entry.

#### PATCH `/entries/<id>` - update

Only send the fields you want to change:

```json
{
  "mood": "calm"
}
```

Returns `200` with the updated entry.

#### DELETE `/entries/<id>`

Returns `200`:
```json
{ "message": "Entry 5 deleted successfully." }
```

---

## Security

- Passwords are hashed with bcrypt, never stored as plain text.
- JWT tokens expire after 1 hour.
- Every route that touches an entry checks that the entry belongs to the logged-in user. Wrong user gets a `403`.
- Requests without a token get `401`.
- The login error message is kept vague on purpose so you can't tell whether an email exists or not.

---

## Status Codes

| Code | Meaning                              |
|------|--------------------------------------|
| 200  | OK                                   |
| 201  | Created                              |
| 400  | Bad request, missing or invalid data |
| 401  | Not authenticated                    |
| 403  | Authenticated but wrong user         |
| 404  | Not found                            |
