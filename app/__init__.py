# Imports for Flask application factory, session handling, and localization helpers
from flask import Flask, session

from app.translations import get_lang, get_translations


# Factory function that initializes and configures the Flask app
def create_app() -> Flask:
    """Create and configure the Flask application without DB or auth."""
    app = Flask(__name__)
    # Secret key used to sign session cookies (e.g., selected recipes and language)
    app.secret_key = "dev-recipe-scaler-key"

    # Inject active language and translation dictionary into every Jinja2 template
    @app.context_processor
    def inject_translations():
        lang = get_lang(session.get("lang"))
        return {"lang": lang, "t": get_translations(lang)}

    # Register main application routes blueprint
    from app.routes import bp
    app.register_blueprint(bp)

    return app