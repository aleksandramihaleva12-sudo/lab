import os
import sqlite3
from flask import Flask, g, render_template, request, redirect, url_for, session
import models

DATABASE_PATH = os.path.join(os.path.dirname(__file__), "app.db")


def create_app():
    app = Flask(__name__, static_folder="static", template_folder="templates")
    app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "dev-secret")
    app.config["DATABASE"] = DATABASE_PATH

    @app.before_request
    def _connect_db():
        if "db" not in g:
            g.db = sqlite3.connect(app.config["DATABASE"])
            g.db.row_factory = sqlite3.Row

    @app.teardown_request
    def _close_db(exc):
        db = g.pop("db", None)
        if db is not None:
            db.close()

    @app.route("/")
    def index():
        return render_template("index.html")

    @app.route("/login")
    def login_page():
        return render_template("login.html")

    @app.route("/register")
    def register_page():
        return render_template("register.html")

    @app.post("/auth/register")
    def auth_register():
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        if not email or not password:
            return redirect(url_for("register_page") + "?error=empty")
        try:
            models.create_user(g.db, email, password)
        except ValueError as e:
            if str(e) == "user_exists":
                return redirect(url_for("register_page") + "?error=exists")
            return redirect(url_for("register_page") + "?error=unknown")
        return redirect(url_for("login_page") + "?registered=1")

    @app.post("/auth/login")
    def auth_login():
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password") or ""
        if not email or not password:
            return redirect(url_for("login_page") + "?error=empty")
        user = models.verify_user(g.db, email, password)
        if not user:
            return redirect(url_for("login_page") + "?error=invalid")
        session["user_id"] = int(user["id"])
        session["user_email"] = user["email"]
        return redirect(url_for("index"))

    @app.post("/auth/logout")
    def auth_logout():
        session.clear()
        return redirect(url_for("login_page"))

    @app.cli.command("init-db")
    def init_db_command():
        init_db(app)
        print("DB initialized")

    @app.post("/_analyze_test")
    def analyze_test():
        from flask import jsonify
        if "file" not in request.files:
            return jsonify({"ok": False, "error": {"code": "no_file", "message": "file is required"}}), 400
        file = request.files["file"]
        try:
            import services.ai as ai
            result = ai.analyze_image(file.read())
            return jsonify({"ok": True, "data": result})
        except RuntimeError as e:
            return jsonify({"ok": False, "error": {"code": str(e), "message": "AI error"}}), 502
        except Exception as e:
            return jsonify({"ok": False, "error": {"code": "unexpected", "message": str(e)}}), 500

    @app.post("/meals")
    def create_meal_route():
        from flask import jsonify
        if "user_id" not in session:
            return jsonify({"ok": False, "error": {"code": "unauthorized", "message": "login required"}}), 401
        if "file" not in request.files:
            return jsonify({"ok": False, "error": {"code": "no_file", "message": "file is required"}}), 400
        file = request.files["file"]
        try:
            import services.ai as ai
            analysis = ai.analyze_image(file.read())
            meal = models.create_meal(
                g.db,
                user_id=int(session["user_id"]),
                name=analysis["name"],
                calories=int(analysis["calories"]),
                mass_grams=int(analysis["mass_grams"]),
                confidence=float(analysis.get("confidence")) if analysis.get("confidence") is not None else None,
            )
            return jsonify({"ok": True, "data": meal}), 201
        except RuntimeError as e:
            return jsonify({"ok": False, "error": {"code": str(e), "message": "AI error"}}), 502
        except Exception as e:
            return jsonify({"ok": False, "error": {"code": "unexpected", "message": str(e)}}), 500

    @app.get("/meals")
    def get_meals_route():
        from flask import jsonify
        if "user_id" not in session:
            return jsonify({"ok": False, "error": {"code": "unauthorized", "message": "login required"}}), 401
        date = (request.args.get("date") or "").strip()
        if not date:
            from datetime import datetime
            date = datetime.utcnow().date().isoformat()
        summary = models.get_meals_by_date(g.db, int(session["user_id"]), date)
        return jsonify({"ok": True, "data": summary})

    return app


def init_db(app: Flask):
    schema = """
    PRAGMA foreign_keys = ON;

    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      email TEXT UNIQUE NOT NULL,
      password_hash TEXT NOT NULL,
      created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS meals (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      user_id INTEGER NOT NULL,
      name TEXT NOT NULL,
      calories INTEGER NOT NULL,
      mass_grams INTEGER NOT NULL,
      confidence REAL NULL,
      taken_at TEXT NOT NULL,
      created_at TEXT NOT NULL,
      FOREIGN KEY (user_id) REFERENCES users(id)
    );

    CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
    CREATE INDEX IF NOT EXISTS idx_meals_user_taken ON meals(user_id, taken_at);
    """
    with app.app_context():
        conn = sqlite3.connect(app.config["DATABASE"])
        try:
            conn.executescript(schema)
            conn.commit()
        finally:
            conn.close()


if __name__ == "__main__":
    app = create_app()
    # Локальный запуск: создаём БД при первом старте
    if not os.path.exists(DATABASE_PATH):
        init_db(app)
    app.run(host="0.0.0.0", port=5000, debug=True)



