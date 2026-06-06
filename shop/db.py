import sqlite3
from datetime import datetime

from werkzeug.security import generate_password_hash

from shop.config import DATABASE


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                name TEXT NOT NULL,
                address TEXT NOT NULL,
                store_credit INTEGER NOT NULL DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                body TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS orders (
                id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                total INTEGER NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                subject TEXT NOT NULL,
                attachment TEXT,
                created_at TEXT NOT NULL
            );
            """
        )
        migrate_password_hashes(db)
        count = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if count == 0:
            seed_db(db)


def migrate_password_hashes(db):
    users = db.execute("SELECT id, password FROM users").fetchall()
    for user in users:
        password = user["password"]
        if password.startswith(("scrypt:", "pbkdf2:")):
            continue
        db.execute("UPDATE users SET password = ? WHERE id = ?", (generate_password_hash(password), user["id"]))
    db.commit()


def seed_db(db):
    db.executemany(
        """
        INSERT INTO users (email, password, name, address, store_credit)
        VALUES (?, ?, ?, ?, ?)
        """,
        [
            ("alice@example.com", generate_password_hash("alicepass"), "Alice Kim", "서울시 강남구 테헤란로 12", 12000),
            ("bob@example.com", generate_password_hash("bobpass"), "Bob Lee", "부산시 해운대구 센텀중앙로 4", 5000),
            ("seller@example.com", generate_password_hash("sellerpass"), "Shop Seller", "인천시 연수구 송도과학로 9", 0),
        ],
    )
    db.executemany(
        """
        INSERT INTO reviews (product_id, user_id, body, created_at)
        VALUES (?, ?, ?, ?)
        """,
        [
            (1, 1, "배송이 빠르고 사이즈도 정사이즈예요.", datetime.utcnow().isoformat()),
            (2, 2, "조명이 부드러워서 침실에 잘 어울립니다.", datetime.utcnow().isoformat()),
        ],
    )
