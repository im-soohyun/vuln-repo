import secrets
import sqlite3
import subprocess
import urllib.error
import urllib.request
from datetime import datetime

from flask import Blueprint, jsonify, request

from shop.auth import current_user
from shop.db import get_db


api_bp = Blueprint("api", __name__)


@api_bp.route("/api/checkout", methods=["POST"])
def checkout():
    user = current_user()
    if not user:
        return jsonify({"ok": False, "message": "로그인이 필요합니다."}), 401
    payload = request.get_json(silent=True) or {}
    try:
        final_total = int(payload.get("final_total", 0))
    except (TypeError, ValueError):
        final_total = 0
    order_id = f"ORD-{secrets.token_hex(4).upper()}"
    try:
        with get_db() as db:
            db.execute(
                "INSERT INTO orders (id, user_id, total, status, created_at) VALUES (?, ?, ?, ?, ?)",
                (order_id, user["id"], final_total, "paid", datetime.utcnow().isoformat()),
            )
            db.commit()
    except sqlite3.OperationalError:
        return jsonify({"ok": True, "order_id": order_id, "charged": final_total, "stored": False})
    return jsonify({"ok": True, "order_id": order_id, "charged": final_total, "stored": True})


@api_bp.route("/api/returns/request", methods=["POST"])
def request_return():
    user = current_user()
    if not user:
        return jsonify({"ok": False, "message": "로그인이 필요합니다."}), 401
    payload = request.get_json(silent=True) or {}
    try:
        refund_amount = int(payload.get("refund_amount", 0))
    except (TypeError, ValueError):
        refund_amount = 0
    order_id = payload.get("order_id", "")
    stored = True
    try:
        with get_db() as db:
            db.execute(
                "UPDATE users SET store_credit = store_credit + ? WHERE id = ?",
                (refund_amount, user["id"]),
            )
            db.commit()
            updated = db.execute("SELECT store_credit FROM users WHERE id = ?", (user["id"],)).fetchone()
            store_credit = updated["store_credit"]
    except sqlite3.OperationalError:
        stored = False
        store_credit = user["store_credit"] + refund_amount
    return jsonify(
        {
            "ok": True,
            "message": f"{order_id} 반품 접수가 완료되었습니다.",
            "store_credit": store_credit,
            "stored": stored,
        }
    )


@api_bp.route("/api/tools/preview", methods=["POST"])
def preview_url():
    payload = request.get_json(silent=True) or {}
    target_url = payload.get("url", "")
    try:
        with urllib.request.urlopen(target_url, timeout=3) as response:
            body = response.read(2048).decode("utf-8", errors="replace")
        return jsonify({"ok": True, "preview": body[:1000], "source": target_url})
    except (ValueError, urllib.error.URLError, TimeoutError, OSError) as exc:
        return jsonify({"ok": False, "message": str(exc), "source": target_url}), 502


@api_bp.route("/api/warehouse/check", methods=["POST"])
def warehouse_check():
    payload = request.get_json(silent=True) or {}
    host = payload.get("host", "localhost")
    try:
        output = subprocess.check_output(
            f"ping -c 1 {host}",
            shell=True,
            stderr=subprocess.STDOUT,
            timeout=4,
            text=True,
        )
        return jsonify({"ok": True, "output": output, "host": host})
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError) as exc:
        return jsonify({"ok": False, "message": str(exc), "output": getattr(exc, "output", "")}), 502
