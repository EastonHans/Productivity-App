"""
config.py
---------
Application configuration loaded from environment variables.
All sensitive values (secret keys, DB URI) should live in .env — never in source control.
Copy .env.example to .env and fill in your values before running the app.
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

# Load variables from .env into the process environment
load_dotenv()


class Config:
    """Base configuration shared across all environments."""

    # Flask session secret — used to sign cookies
    SECRET_KEY = os.environ.get("SECRET_KEY", "fallback-secret-key")

    # JWT signing secret — used to sign access tokens
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "fallback-jwt-secret-key")

    # SQLAlchemy database URI
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///productivity.db")

    # Disable modification tracking to save memory (SQLAlchemy feature)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT access token expiry — 1 hour
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
