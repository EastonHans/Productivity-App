"""
app.py
------
Application factory and entry point for the Productivity API.

Creates the Flask app, wires up extensions, registers blueprints/resources,
and configures Flask-Migrate for database migrations.
"""

from flask import Flask
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager

from config import Config
from models import db, bcrypt


def create_app(config_class=Config):
    """
    Application factory.

    Accepts an optional config object so tests can pass in a test config
    without modifying global state.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # ------------------------------------------------------------------ #
    # Initialise extensions with the app instance
    # ------------------------------------------------------------------ #
    db.init_app(app)
    bcrypt.init_app(app)
    Migrate(app, db)
    JWTManager(app)

    # ------------------------------------------------------------------ #
    # Register route blueprints
    # ------------------------------------------------------------------ #
    from routes.auth_routes import auth_bp
    from routes.entry_routes import entry_bp

    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(entry_bp, url_prefix="/entries")

    return app


# Create the application instance used by Flask CLI and direct execution
app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
