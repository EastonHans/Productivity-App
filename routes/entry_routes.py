"""
routes/entry_routes.py
----------------------
CRUD endpoints for JournalEntry resources.

All routes require a valid JWT (Authorization: Bearer <token>).
Every query is scoped to the authenticated user — users cannot read,
modify, or delete entries belonging to anyone else.

Security model:
    - Missing/invalid JWT           → 401 (handled by @jwt_required decorator)
    - Valid JWT but wrong owner     → 403 (checked explicitly in each handler)
    - Entry not found               → 404
    - Missing required fields       → 400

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


def _check_ownership(entry: JournalEntry, user_id: int):
    """
    Return a 403 response tuple if *entry* does not belong to *user_id*,
    otherwise return None.

    Centralising this check ensures consistent error messages and makes
    it easy to extend (e.g., admin override) in the future.
    """
    if entry.user_id != user_id:
        return jsonify({"error": "You do not have permission to access this entry."}), 403
    return None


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
    """
    user_id = _get_current_user_id()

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
        { "title": "...", "content": "...", "mood": "calm" }

    mood is optional. Returns 201 with the created entry.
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
# GET /entries/<id>  — single entry
# --------------------------------------------------------------------------- #

@entry_bp.route("/<int:entry_id>", methods=["GET"])
@jwt_required()
def get_entry(entry_id):
    """Fetch a single journal entry by ID. Returns 403 if not the owner."""
    user_id = _get_current_user_id()
    entry = db.session.get(JournalEntry, entry_id)

    if not entry:
        return jsonify({"error": "Entry not found."}), 404

    denied = _check_ownership(entry, user_id)
    if denied:
        return denied

    return jsonify({"entry": entry.to_dict()}), 200


# --------------------------------------------------------------------------- #
# PATCH /entries/<id>  — partial update
# --------------------------------------------------------------------------- #

@entry_bp.route("/<int:entry_id>", methods=["PATCH"])
@jwt_required()
def update_entry(entry_id):
    """
    Partially update a journal entry.

    Only fields present in the request body are updated.
    Accepted: title, content, mood.
    """
    user_id = _get_current_user_id()
    entry = db.session.get(JournalEntry, entry_id)

    if not entry:
        return jsonify({"error": "Entry not found."}), 404

    denied = _check_ownership(entry, user_id)
    if denied:
        return denied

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
    """Permanently delete a journal entry. Returns 403 if not the owner."""
    user_id = _get_current_user_id()
    entry = db.session.get(JournalEntry, entry_id)

    if not entry:
        return jsonify({"error": "Entry not found."}), 404

    denied = _check_ownership(entry, user_id)
    if denied:
        return denied

    db.session.delete(entry)
    db.session.commit()

    return jsonify({"message": f"Entry {entry_id} deleted successfully."}), 200
