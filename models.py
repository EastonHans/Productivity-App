"""
models.py
---------
SQLAlchemy ORM models for the Productivity API.

Models:
    User         — stores credentials and owns journal entries.
                   Passwords are hashed with bcrypt via the `password` setter.
    JournalEntry — the user-owned resource (title, content, mood).
                   Cascades: deleting a User removes all their entries.
"""

from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt

# These instances are created here and later initialised with the app in app.py
db = SQLAlchemy()
bcrypt = Bcrypt()


class User(db.Model):
    """
    Represents an application user.

    Attributes:
        id          -- primary key
        username    -- unique display name
        email       -- unique email address used for login
        _password   -- bcrypt-hashed password (never stored in plain text)
        created_at  -- UTC timestamp of account creation
        entries     -- back-reference to this user's JournalEntry rows
    """

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), nullable=False, unique=True)
    email = db.Column(db.String(120), nullable=False, unique=True)

    # Store only the hash — the column is named with an underscore to signal
    # it should not be set directly; use the `password` property instead.
    _password = db.Column("password", db.String(128), nullable=False)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # One-to-many: one user → many journal entries
    entries = db.relationship(
        "JournalEntry",
        back_populates="user",
        cascade="all, delete-orphan",  # deleting a user removes their entries
        lazy="dynamic",
    )

    # ------------------------------------------------------------------
    # Password helpers
    # ------------------------------------------------------------------

    @property
    def password(self):
        """Reading the password attribute directly is intentionally blocked."""
        raise AttributeError("Password is write-only.")

    @password.setter
    def password(self, plain_text: str):
        """Hash and store a plain-text password using bcrypt."""
        self._password = bcrypt.generate_password_hash(plain_text).decode("utf-8")

    def check_password(self, plain_text: str) -> bool:
        """Return True if *plain_text* matches the stored hash."""
        return bcrypt.check_password_hash(self._password, plain_text)

    def to_dict(self) -> dict:
        """Serialise the user to a JSON-safe dict (no password field)."""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "created_at": self.created_at.isoformat(),
        }

    def __repr__(self):
        return f"<User id={self.id} username={self.username!r}>"


class JournalEntry(db.Model):
    """
    A single journal entry belonging to one user.

    Attributes:
        id         -- primary key
        title      -- short summary of the entry (required)
        content    -- full body text of the entry (required)
        mood       -- optional mood tag (e.g. 'happy', 'anxious', 'calm')
        created_at -- UTC timestamp when entry was created
        updated_at -- UTC timestamp of last edit
        user_id    -- foreign key to the owning User
        user       -- ORM relationship back to User
    """

    __tablename__ = "journal_entries"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)

    # Optional mood tag — no enum constraint so users can type freely
    mood = db.Column(db.String(50), nullable=True)

    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # Foreign key links every entry to exactly one user
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)

    # Many-to-one: many entries → one user
    user = db.relationship("User", back_populates="entries")

    def to_dict(self) -> dict:
        """Serialise the entry to a JSON-safe dict."""
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "mood": self.mood,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat(),
            "user_id": self.user_id,
        }

    def __repr__(self):
        return f"<JournalEntry id={self.id} title={self.title!r} user_id={self.user_id}>"
