import os
from flask import Flask, make_response, send_from_directory
from extensions import csrf, db

def create_app():
    app = Flask(__name__)

    # Core configuration
    project_dir = os.path.abspath(os.path.dirname(__file__))
    os.makedirs(app.instance_path, exist_ok=True)

    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-secret"),
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{os.path.join(project_dir, 'instance', 'taekook.db')}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    # Initialize extensions
    db.init_app(app)
    csrf.init_app(app)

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