"""
routes/entry_routes.py
----------------------
CRUD endpoints for JournalEntry resources.

All routes require a valid JWT (Authorization: Bearer <token>).
Every query is scoped to the authenticated user — users cannot read,
modify, or delete entries belonging to anyone else.

Endpoints:
    GET    /entries          — list the current user's entries (paginated)
    POST   /entries          — create a new entry
    GET    /entries/<id>     — fetch a single entry by ID
    PATCH  /entries/<id>     — update an entry's fields
    DELETE /entries/<id>     — delete an entry
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from models import db, JournalEntry

entry_bp = Blueprint("entries", __name__)


def _get_current_user_id() -> int:
    """Decode the JWT identity string and return an integer user ID."""
    return int(get_jwt_identity())
