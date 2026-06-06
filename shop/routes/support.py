import secrets
import sqlite3
from datetime import datetime

from flask import Blueprint, abort, render_template, request, send_from_directory
from werkzeug.utils import secure_filename

from shop.auth import current_user
from shop.config import UPLOAD_DIR
from shop.db import get_db


support_bp = Blueprint("support", __name__)


@support_bp.route("/support", methods=["GET", "POST"])
def support():
    message = None
    error = None
    saved_name = None
    if request.method == "POST":
        user = current_user()
        subject = request.form.get("subject", "문의")
        attachment = request.files.get("attachment")
        try:
            if attachment and attachment.filename:
                saved_name = f"{secrets.token_hex(4)}-{secure_filename(attachment.filename)}"
                attachment.save(UPLOAD_DIR / saved_name)
            with get_db() as db:
                db.execute(
                    "INSERT INTO tickets (user_id, subject, attachment, created_at) VALUES (?, ?, ?, ?)",
                    (user["id"] if user else None, subject, saved_name, datetime.utcnow().isoformat()),
                )
                db.commit()
            message = "문의가 접수되었습니다."
        except (OSError, sqlite3.OperationalError):
            error = "문의 접수가 지연되고 있습니다. 첨부파일을 줄이거나 잠시 후 다시 시도해주세요."
    upload_url = f"/uploads/{saved_name}" if saved_name else None
    return render_template("support.html", message=message, error=error, upload_url=upload_url)


@support_bp.route("/uploads/<path:filename>")
def uploaded_file(filename):
    if not current_user():
        abort(403)
    return send_from_directory(UPLOAD_DIR, filename)
