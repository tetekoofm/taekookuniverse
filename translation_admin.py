import hashlib
import hmac
import os
import re
from functools import wraps

from flask import (
    Blueprint, abort, current_app, flash, redirect,
    render_template, request, session, url_for
)

from extensions import db
from models import Translation
from translations import SUPPORTED_LANGUAGES


translation_admin_bp = Blueprint(
    "translation_admin",
    __name__,
    template_folder="templates"
)


def get_admin_path():
    """Return a validated private URL path from the environment."""

    path = os.environ.get("TKU_ADMIN_PATH", "").strip()

    if not re.fullmatch(r"[A-Za-z0-9_-]{20,200}", path):
        return None

    return f"/{path}"

def admin_session_valid():
    configured_password = os.environ.get("TKU_ADMIN_PASSWORD", "")

    if not configured_password:
        return False

    current_hash = hmac.new(
        current_app.secret_key.encode("utf-8"),
        configured_password.encode("utf-8"),
        hashlib.sha256
    ).hexdigest()

    stored_hash = session.get("tku_admin_password_hash", "")

    return (
        session.get("tku_translation_admin") is True
        and hmac.compare_digest(stored_hash, current_hash)
    )

def admin_login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not admin_session_valid():
            session.pop("tku_translation_admin", None)
            session.pop("tku_admin_password_hash", None)
            return redirect(url_for("translation_admin.login"))

        return view(*args, **kwargs)

    return wrapped_view

@translation_admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if admin_session_valid():
        return redirect(url_for("translation_admin.dashboard"))

    session.pop("tku_translation_admin", None)
    session.pop("tku_admin_password_hash", None)

    if request.method == "POST":
        configured_password = os.environ.get("TKU_ADMIN_PASSWORD", "")

        if not configured_password:
            abort(503)

        submitted_password = request.form.get("password", "")

        if hmac.compare_digest(submitted_password, configured_password):
            session["tku_translation_admin"] = True
            session["tku_admin_password_hash"] = hmac.new(
                current_app.secret_key.encode("utf-8"),
                configured_password.encode("utf-8"),
                hashlib.sha256
            ).hexdigest()
            session.permanent = True

            return redirect(url_for("translation_admin.dashboard"))

        flash("Incorrect password.", "error")

    return render_template("translation_admin/login.html")


@translation_admin_bp.route("/logout", methods=["POST"])
@admin_login_required
def logout():
    session.pop("tku_translation_admin", None)
    session.pop("tku_admin_password_hash", None)

    return redirect(url_for("translation_admin.login"))


@translation_admin_bp.route("/")
@admin_login_required
def dashboard():
    language = request.args.get("language", "").strip()
    status = request.args.get("status", "").strip()

    query = Translation.query

    if language in SUPPORTED_LANGUAGES and language != "en":
        query = query.filter_by(language=language)
    else:
        language = ""

    valid_statuses = {
        "draft", "review", "approved", "needs_update"
    }

    if status in valid_statuses:
        query = query.filter_by(status=status)
    else:
        status = ""

    page = request.args.get("page", 1, type=int)
    page = max(page or 1, 1)

    pagination = query.order_by(
        Translation.language,
        Translation.content_key
    ).paginate(
        page=page,
        per_page=50,
        error_out=False
    )

    return render_template(
        "translation_admin/dashboard.html",
        translations=pagination.items,
        pagination=pagination,
        languages=SUPPORTED_LANGUAGES,
        selected_language=language,
        selected_status=status,
    )


@translation_admin_bp.route(
    "/translation/<int:translation_id>",
    methods=["POST"]
)
@admin_login_required
def update_translation(translation_id):
    translation = db.session.get(Translation, translation_id)

    if translation is None:
        abort(404)

    translated_text = request.form.get(
        "translated_text", ""
    ).strip()

    status = request.form.get("status", "").strip()

    valid_statuses = {
        "draft", "review", "approved", "needs_update"
    }

    if status not in valid_statuses:
        abort(400)

    if status == "approved" and not translated_text:
        flash(
            "A translation cannot be approved while empty.",
            "error"
        )
        return redirect(url_for("translation_admin.dashboard"))

    translation.translated_text = translated_text or None
    translation.status = status

    db.session.commit()

    flash("Translation updated.", "success")

    return redirect(url_for("translation_admin.dashboard"))
