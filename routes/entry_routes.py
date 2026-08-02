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


# --------------------------------------------------------------------------- #
# POST /entries  — create
# --------------------------------------------------------------------------- #

@entry_bp.route("", methods=["POST"])
@jwt_required()
def create_entry():
    """
    Create a new journal entry for the authenticated user.

    Expected JSON body:
        {
            "title":   "Morning thoughts",
            "content": "Today I ...",
            "mood":    "calm"          // optional
        }

    Returns 201 with the created entry on success.
    Returns 400 if required fields are missing.
    """
    user_id = _get_current_user_id()
    data = request.get_json()

    missing = [f for f in ("title", "content") if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    entry = JournalEntry(
        title=data["title"].strip(),
        content=data["content"].strip(),
        mood=data.get("mood", "").strip() or None,
        user_id=user_id,
    )

    db.session.add(entry)
    db.session.commit()

    return jsonify({"entry": entry.to_dict()}), 201


# --------------------------------------------------------------------------- #
# GET /entries/<id>  — single entry read
# --------------------------------------------------------------------------- #

@entry_bp.route("/<int:entry_id>", methods=["GET"])
@jwt_required()
def get_entry(entry_id):
    """
    Fetch a single journal entry by its ID.

    Returns 200 with the entry on success.
    Returns 403 if the entry belongs to a different user.
    Returns 404 if the entry does not exist.
    """
    user_id = _get_current_user_id()
    entry = db.session.get(JournalEntry, entry_id)

    if not entry:
        return jsonify({"error": "Entry not found."}), 404

    # Ownership check — prevent users from reading each other's entries
    if entry.user_id != user_id:
        return jsonify({"error": "You do not have permission to view this entry."}), 403

    return jsonify({"entry": entry.to_dict()}), 200


# --------------------------------------------------------------------------- #
# PATCH /entries/<id>  — update
# --------------------------------------------------------------------------- #

@entry_bp.route("/<int:entry_id>", methods=["PATCH"])
@jwt_required()
def update_entry(entry_id):
    """
    Partially update an existing journal entry.

    Only the fields included in the request body will be updated.
    Accepted fields: title, content, mood.

    Returns 200 with the updated entry on success.
    Returns 400 if no valid fields are provided or a required field is empty.
    Returns 403 if the entry belongs to a different user.
    Returns 404 if the entry does not exist.
    """
    user_id = _get_current_user_id()
    entry = db.session.get(JournalEntry, entry_id)

    if not entry:
        return jsonify({"error": "Entry not found."}), 404

    if entry.user_id != user_id:
        return jsonify({"error": "You do not have permission to edit this entry."}), 403

    data = request.get_json()
    updated = False

    if "title" in data:
        title = data["title"].strip()
        if not title:
            return jsonify({"error": "Title cannot be empty."}), 400
        entry.title = title
        updated = True

    if "content" in data:
        content = data["content"].strip()
        if not content:
            return jsonify({"error": "Content cannot be empty."}), 400
        entry.content = content
        updated = True

    if "mood" in data:
        # Sending mood: null or mood: "" clears the field
        entry.mood = data["mood"].strip() if data["mood"] else None
        updated = True

    if not updated:
        return jsonify({"error": "No valid fields provided to update."}), 400

    db.session.commit()
    return jsonify({"entry": entry.to_dict()}), 200


# --------------------------------------------------------------------------- #
# DELETE /entries/<id>  — delete
# --------------------------------------------------------------------------- #

@entry_bp.route("/<int:entry_id>", methods=["DELETE"])
@jwt_required()
def delete_entry(entry_id):
    """
    Permanently delete a journal entry.

    Returns 200 with a confirmation message on success.
    Returns 403 if the entry belongs to a different user.
    Returns 404 if the entry does not exist.
    """
    user_id = _get_current_user_id()
    entry = db.session.get(JournalEntry, entry_id)

    if not entry:
        return jsonify({"error": "Entry not found."}), 404

    if entry.user_id != user_id:
        return jsonify({"error": "You do not have permission to delete this entry."}), 403

    db.session.delete(entry)
    db.session.commit()

    return jsonify({"message": f"Entry {entry_id} deleted successfully."}), 200
