import sqlite3
from datetime import datetime
from typing import Optional, Dict, Any
from werkzeug.security import generate_password_hash, check_password_hash


def get_user_by_email(conn: sqlite3.Connection, email: str) -> Optional[sqlite3.Row]:
    cur = conn.execute("SELECT * FROM users WHERE email = ?", (email,))
    row = cur.fetchone()
    return row


def create_user(conn: sqlite3.Connection, email: str, password: str) -> Dict[str, Any]:
    if get_user_by_email(conn, email):
        raise ValueError("user_exists")
    password_hash = generate_password_hash(password)
    created_at = datetime.utcnow().isoformat()
    cur = conn.execute(
        "INSERT INTO users (email, password_hash, created_at) VALUES (?, ?, ?)",
        (email, password_hash, created_at),
    )
    conn.commit()
    user_id = cur.lastrowid
    return {"id": user_id, "email": email, "created_at": created_at}


def verify_user(conn: sqlite3.Connection, email: str, password: str) -> Optional[sqlite3.Row]:
    user = get_user_by_email(conn, email)
    if not user:
        return None
    if not check_password_hash(user["password_hash"], password):
        return None
    return user


def create_meal(
    conn: sqlite3.Connection,
    user_id: int,
    name: str,
    calories: int,
    mass_grams: int,
    confidence: float | None,
) -> Dict[str, Any]:
    now_iso = datetime.utcnow().isoformat()
    taken_at = now_iso  # автозаполнение текущим временем
    cur = conn.execute(
        """
        INSERT INTO meals (user_id, name, calories, mass_grams, confidence, taken_at, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (user_id, name, int(calories), int(mass_grams), confidence, taken_at, now_iso),
    )
    conn.commit()
    meal_id = cur.lastrowid
    return {
        "id": meal_id,
        "user_id": user_id,
        "name": name,
        "calories": int(calories),
        "mass_grams": int(mass_grams),
        "confidence": float(confidence) if confidence is not None else None,
        "taken_at": taken_at,
        "created_at": now_iso,
    }


def get_meals_by_date(conn: sqlite3.Connection, user_id: int, date_yyyy_mm_dd: str) -> Dict[str, Any]:
    # SQLite понимает ISO‑8601; фильтруем по дате
    rows = conn.execute(
        """
        SELECT id, user_id, name, calories, mass_grams, confidence, taken_at, created_at
        FROM meals
        WHERE user_id = ? AND date(taken_at) = date(?)
        ORDER BY taken_at ASC
        """,
        (user_id, date_yyyy_mm_dd),
    ).fetchall()
    items = [dict(r) for r in rows]
    total_calories = sum(int(r["calories"]) for r in rows)
    count = len(rows)
    return {"items": items, "totalCalories": total_calories, "count": count}


