import os
from flask import Flask, make_response, send_from_directory, session, request, redirect, url_for
from translations import (
    SUPPORTED_LANGUAGES,
    get_approved_translations,
    get_valid_language,
    translate_text
)
from extensions import csrf, db
from urllib.parse import urlparse

def create_app():
    app = Flask(__name__)

    # Core configuration
    secret_key = os.environ.get("SECRET_KEY")

    if not secret_key:
        raise RuntimeError("SECRET_KEY must be configured.")

    project_dir = os.path.abspath(os.path.dirname(__file__))
    os.makedirs(app.instance_path, exist_ok=True)

    app.config.update(
        SECRET_KEY=secret_key,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=True,
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{os.path.join(project_dir, 'instance', 'taekook.db')}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        PERMANENT_SESSION_LIFETIME=1800
    )

    # Initialize extensions
    db.init_app(app)
    csrf.init_app(app)

    # Language preference
    @app.before_request
    def set_visitor_language():
        session["language"] = get_valid_language(
            session.get("language", "en")
        )

    @app.context_processor
    def inject_language():
        language = get_valid_language(session.get("language", "en"))

        def has_custom_translation(content_key):
            if language == "en":
                return False

            return content_key in get_approved_translations(language)

        return {
            "current_language": language,
            "supported_languages": SUPPORTED_LANGUAGES,
            "t": lambda key, source: translate_text(key, source, language),
            "has_custom_translation": has_custom_translation
        }

    @app.route("/set-language/<language>")
    def set_language(language):
        language = get_valid_language(language)
        session["language"] = language

        referrer = request.referrer

        if referrer:
            parsed_referrer = urlparse(referrer)

            if parsed_referrer.netloc == request.host:
                return redirect(referrer)

        return redirect(url_for("main.home"))

    # Register blueprints
    from routes.games import games_bp
    from routes.main import main_bp
    from routes.media import media_bp
    from routes.projects import projects_bp
    from routes.support import support_bp
    from routes.updates import updates_bp

    for bp in (
        main_bp,
        updates_bp,
        media_bp,
        support_bp,
        projects_bp,
        games_bp,
    ):
        app.register_blueprint(bp)

    # Private translation administration
    from translation_admin import (
        translation_admin_bp,
        get_admin_path,
    )

    admin_path = get_admin_path()

    if admin_path and os.environ.get("TKU_ADMIN_PASSWORD"):
        app.register_blueprint(
            translation_admin_bp,
            url_prefix=admin_path
        )

    # Root-level PWA service worker
    @app.route("/service-worker.js")
    def service_worker():
        response = make_response(
            send_from_directory(
                app.static_folder,
                "service-worker.js",
                mimetype="application/javascript",
            )
        )
        response.headers["Service-Worker-Allowed"] = "/"
        response.headers["Cache-Control"] = "no-cache"
        return response

    return app


app = create_app()

if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "true").lower() == "true"
    app.run(
        debug=debug_mode,
        host="0.0.0.0",
        port=8888,
    )