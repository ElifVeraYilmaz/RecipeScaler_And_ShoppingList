from flask import Flask


def create_app() -> Flask:
    """Create and configure the Flask application without DB or auth."""
    app = Flask(__name__)
    app.secret_key = "dev-recipe-scaler-key"

    from app.routes import bp
    app.register_blueprint(bp)

    return app
