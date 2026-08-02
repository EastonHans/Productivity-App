"""
routes/auth_routes.py
---------------------
Authentication endpoints using Flask-JWT-Extended.

Endpoints:
    POST /auth/register  — create a new account
    POST /auth/login     — exchange credentials for a JWT access token
    GET  /auth/me        — return the current user's profile (requires JWT)
    DELETE /auth/logout  — client-side token discard; server confirms

JWT tokens are stateless — the client stores the token and sends it in the
Authorization header as: Bearer <token>
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity,
)

from models import db, User

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    """
    Register a new user.

    Expected JSON body:
        {
            "username": "alice",
            "email": "alice@example.com",
            "password": "securepassword"
        }

    Returns 201 with the new user object and a JWT on success.
    Returns 400 if required fields are missing or the email/username is taken.
    """
    data = request.get_json()

    # Validate that all required fields are present
    missing = [f for f in ("username", "email", "password") if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    username = data["username"].strip()
    email = data["email"].strip().lower()
    password = data["password"]

    # Enforce minimum password length and basic email format
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters."}), 400
    if "@" not in email or "." not in email.split("@")[-1]:
        return jsonify({"error": "Please provide a valid email address."}), 400

    # Check for duplicate email or username
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "An account with that email already exists."}), 400
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "That username is already taken."}), 400

    # Create the user — the password setter hashes automatically via bcrypt
    user = User(username=username, email=email)
    user.password = password

    db.session.add(user)
    db.session.commit()

    # Issue a JWT so the user is immediately logged in after registering
    access_token = create_access_token(identity=str(user.id))

    return (
        jsonify({"user": user.to_dict(), "access_token": access_token}),
        201,
    )


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Log in with email and password.

    Expected JSON body:
        {
            "email": "alice@example.com",
            "password": "securepassword"
        }

    Returns 200 with the user object and a JWT on success.
    Returns 400 if fields are missing.
    Returns 401 if credentials are invalid (deliberately vague to prevent enumeration).
    """
    data = request.get_json()

    missing = [f for f in ("email", "password") if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    email = data["email"].strip().lower()
    password = data["password"]

    # Use a generic error to avoid leaking whether the email exists in the system
    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password."}), 401

    access_token = create_access_token(identity=str(user.id))

    return jsonify({"user": user.to_dict(), "access_token": access_token}), 200


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def me():
    """
    Return the profile of the currently authenticated user.

    Requires: Authorization: Bearer <token>

    Returns 200 with the user object.
    Returns 401 if the token is missing or invalid (handled by Flask-JWT-Extended).
    Returns 404 if the user no longer exists (e.g., deleted after token was issued).
    """
    user_id = int(get_jwt_identity())
    user = db.session.get(User, user_id)

    if not user:
        return jsonify({"error": "User not found."}), 404

    return jsonify({"user": user.to_dict()}), 200


@auth_bp.route("/logout", methods=["DELETE"])
@jwt_required()
def logout():
    """
    Log out the current user.

    JWTs are stateless — the server cannot invalidate them without a block-list.
    The client is responsible for discarding the token from storage.
    This endpoint confirms the request and can be extended with a token
    block-list (e.g., Redis) if server-side invalidation is required later.

    Returns 200 with a confirmation message.
    """
    return jsonify({"message": "Logged out successfully. Please discard your token."}), 200
