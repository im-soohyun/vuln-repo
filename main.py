import secrets

from flask import Flask, jsonify, request, session

from shop.auth import current_user
from shop.config import SECRET_KEY, UPLOAD_DIR
from shop.db import init_db
from shop.routes.account import account_bp
from shop.routes.api import api_bp
from shop.routes.catalog import catalog_bp
from shop.routes.support import support_bp


BLUEPRINTS = (
    catalog_bp,
    account_bp,
    api_bp,
    support_bp,
)


def create_app():
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.secret_key = SECRET_KEY

    UPLOAD_DIR.mkdir(exist_ok=True)
    init_db()

    for blueprint in BLUEPRINTS:
        app.register_blueprint(blueprint)

    @app.before_request
    def validate_csrf_token():
        if request.method not in {"POST", "PUT", "PATCH", "DELETE"}:
            return None
        expected = session.get("csrf_token")
        supplied = request.form.get("_csrf_token") or request.headers.get("X-CSRF-Token")
        if not expected or not supplied or not secrets.compare_digest(expected, supplied):
            if request.path.startswith("/api/"):
                return jsonify({"ok": False, "message": "CSRF token is invalid."}), 403
            return "CSRF token is invalid.", 403
        return None

    @app.context_processor
    def inject_globals():
        session.setdefault("csrf_token", secrets.token_urlsafe(32))
        return {"current_user": current_user(), "csrf_token": session["csrf_token"]}

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
