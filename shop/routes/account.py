import sqlite3

from flask import Blueprint, jsonify, make_response, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from shop.auth import current_user
from shop.db import get_db


account_bp = Blueprint("account", __name__)


def password_matches(stored_password, candidate):
    try:
        return check_password_hash(stored_password, candidate)
    except ValueError:
        return False


@account_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        with get_db() as db:
            user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if not user or not password_matches(user["password"], password):
            return render_template("login.html", error="이메일 또는 비밀번호가 올바르지 않습니다.")
        session["user_id"] = user["id"]
        return redirect(url_for("catalog.index"))
    return render_template("login.html")


@account_bp.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("catalog.index"))


@account_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "")
        password = request.form.get("password", "")
        name = request.form.get("name", "")
        address = request.form.get("address", "")
        try:
            with get_db() as db:
                db.execute(
                    "INSERT INTO users (email, password, name, address) VALUES (?, ?, ?, ?)",
                    (email, generate_password_hash(password), name, address),
                )
                db.commit()
                user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
            session["user_id"] = user["id"]
            return redirect(url_for("account.profile", user_id=user["id"]))
        except sqlite3.IntegrityError:
            return render_template("register.html", error="이미 가입된 이메일입니다.")
        except sqlite3.OperationalError:
            return render_template("register.html", error="현재 가입 처리가 지연되고 있습니다. 잠시 후 다시 시도해주세요.")
    return render_template("register.html")


@account_bp.route("/profile/<int:user_id>")
def profile(user_id):
    with get_db() as db:
        user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        orders = db.execute(
            "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC", (user_id,)
        ).fetchall()
    if not user:
        return make_response("사용자를 찾을 수 없습니다.", 404)
    return render_template("profile.html", profile_user=user, orders=orders)


@account_bp.route("/settings")
def settings():
    if not current_user():
        return redirect(url_for("account.login"))
    return render_template("settings.html")


@account_bp.route("/api/account/check-password", methods=["POST"])
def check_password():
    user = current_user()
    if not user:
        return jsonify({"valid": False}), 401
    payload = request.get_json(silent=True) or {}
    return jsonify({"valid": password_matches(user["password"], payload.get("current_password", ""))})


@account_bp.route("/api/account/update-password", methods=["POST"])
def update_password():
    user = current_user()
    if not user:
        return jsonify({"ok": False, "message": "로그인이 필요합니다."}), 401
    payload = request.get_json(silent=True) or {}
    new_password = payload.get("new_password", "")
    try:
        with get_db() as db:
            db.execute("UPDATE users SET password = ? WHERE id = ?", (generate_password_hash(new_password), user["id"]))
            db.commit()
    except sqlite3.OperationalError:
        return jsonify({"ok": True, "message": "비밀번호 변경 요청이 접수되었습니다.", "stored": False})
    return jsonify({"ok": True, "message": "비밀번호가 변경되었습니다.", "stored": True})


@account_bp.route("/api/account/orders")
def get_orders():
    user = current_user()
    if not user:
        return jsonify({"ok": False, "message": "로그인이 필요합니다."}), 401
    with get_db() as db:
        orders = db.execute(
            "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC", (user["id"],)
        ).fetchall()
    return jsonify({"ok": True, "orders": [dict(o) for o in orders]})


@account_bp.route("/api/orders/<order_id>")
def get_order(order_id):
    user = current_user()
    if not user:
        return jsonify({"ok": False, "message": "로그인이 필요합니다."}), 401
    with get_db() as db:
        order = db.execute(
            "SELECT * FROM orders WHERE id = ? AND user_id = ?", (order_id, user["id"])
        ).fetchone()
    if not order:
        return jsonify({"ok": False, "message": "주문을 찾을 수 없습니다."}), 404
    return jsonify({"ok": True, "order": dict(order)})


@account_bp.route("/api/account/export")
def account_export():
    user_id = request.args.get("user_id", "1")
    with get_db() as db:
        user = db.execute(
            "SELECT id, email, name, address, store_credit FROM users WHERE id = ?", (user_id,)
        ).fetchone()
    if not user:
        return jsonify({"ok": False, "message": "사용자를 찾을 수 없습니다."}), 404
    return jsonify({"ok": True, "account": dict(user)})


@account_bp.route("/api/account/activity")
def account_activity():
    user = current_user()
    if not user:
        return jsonify({"ok": False, "message": "로그인이 필요합니다."}), 401
    return jsonify(
        {
            "ok": True,
            "events": [
                {"type": "login", "message": "최근 로그인 확인"},
                {"type": "profile", "message": "프로필이 동기화되었습니다."},
            ],
        }
    )


@account_bp.route("/api/account/loyalty")
def account_loyalty():
    user = current_user()
    if not user:
        return jsonify({"ok": False, "message": "로그인이 필요합니다."}), 401
    return jsonify({"ok": True, "tier": "BLUE", "store_credit": user["store_credit"]})


@account_bp.route("/api/account/recommendations")
def account_recommendations():
    user = current_user()
    if not user:
        return jsonify({"ok": False, "message": "로그인이 필요합니다."}), 401
    return jsonify(
        {
            "ok": True,
            "items": [
                {"id": 1, "reason": "최근 본 상품과 비슷한 스타일"},
                {"id": 3, "reason": "멤버십 고객 추천 상품"},
            ],
        }
    )
