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


# --------------------------------------------------------------------------- #
# GET /entries  — paginated list
# --------------------------------------------------------------------------- #

@entry_bp.route("", methods=["GET"])
@jwt_required()
def get_entries():
    """
    Return a paginated list of the authenticated user's journal entries,
    ordered by most recently created first.

    Query params:
        page     (int, default 1)   — page number (1-indexed)
        per_page (int, default 10)  — entries per page (max 50)

    Returns 200 with pagination metadata and the entries array.
    """
    user_id = _get_current_user_id()

    # Parse and clamp pagination params to prevent abuse
    try:
        page = max(1, int(request.args.get("page", 1)))
        per_page = min(50, max(1, int(request.args.get("per_page", 10))))
    except ValueError:
        return jsonify({"error": "page and per_page must be integers."}), 400

    pagination = (
        JournalEntry.query
        .filter_by(user_id=user_id)
        .order_by(JournalEntry.created_at.desc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )

    return jsonify({
        "entries":  [e.to_dict() for e in pagination.items],
        "total":    pagination.total,
        "page":     pagination.page,
        "per_page": pagination.per_page,
        "pages":    pagination.pages,
    }), 200
