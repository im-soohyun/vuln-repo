from datetime import datetime
import sqlite3

from flask import Blueprint, make_response, redirect, render_template, request, url_for

from shop.auth import current_user
from shop.data import PRODUCTS
from shop.db import get_db


catalog_bp = Blueprint("catalog", __name__)


@catalog_bp.route("/")
def index():
    return render_template("index.html", products=PRODUCTS.values())


@catalog_bp.route("/product/<int:product_id>")
def product(product_id):
    item = PRODUCTS.get(product_id)
    if not item:
        return make_response("상품을 찾을 수 없습니다.", 404)
    with get_db() as db:
        reviews = db.execute(
            """
            SELECT reviews.*, users.name
            FROM reviews JOIN users ON users.id = reviews.user_id
            WHERE product_id = ?
            ORDER BY reviews.id DESC
            """,
            (product_id,),
        ).fetchall()
    return render_template("product.html", product=item, reviews=reviews)


@catalog_bp.route("/product/<int:product_id>/reviews", methods=["POST"])
def add_review(product_id):
    user = current_user()
    if not user:
        return redirect(url_for("account.login"))
    body = request.form.get("body", "")
    try:
        with get_db() as db:
            db.execute(
                "INSERT INTO reviews (product_id, user_id, body, created_at) VALUES (?, ?, ?, ?)",
                (product_id, user["id"], body, datetime.utcnow().isoformat()),
            )
            db.commit()
    except sqlite3.OperationalError:
        pass
    return redirect(url_for("catalog.product", product_id=product_id))


@catalog_bp.route("/cart")
def cart():
    return render_template("cart.html", products=PRODUCTS.values())


@catalog_bp.route("/returns")
def returns():
    return render_template("returns.html")


@catalog_bp.route("/promo/continue")
def promo_continue():
    next_url = request.args.get("next", url_for("catalog.index"))
    return redirect(next_url)


@catalog_bp.route("/seller")
def seller_tools():
    return render_template("seller.html")
