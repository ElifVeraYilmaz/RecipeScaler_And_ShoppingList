from flask import Flask, session

from app.translations import get_lang, get_translations


def create_app() -> Flask:
    """Create and configure the Flask application without DB or auth."""
    app = Flask(__name__)
    app.secret_key = "dev-recipe-scaler-key"

    @app.context_processor
    def inject_translations():
        lang = get_lang(session.get("lang"))
        return {"lang": lang, "t": get_translations(lang)}

    from app.routes import bp
    app.register_blueprint(bp)

    return app
