
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, send_file
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from datetime import datetime, date
import csv
import io
import os

APP_NAME = "Cloud-Based Personal Expense Tracker (Local Demo)"

def create_app():
    app = Flask(__name__)
    # Simple secret key for demo — change in production
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-key-change-me")
    app.config["DATABASE"] = os.path.join(app.root_path, "expense_tracker.db")
    init_db(app.config["DATABASE"])
    return app

def get_db(db_path):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def init_db(db_path):
    conn = get_db(db_path)
    cur = conn.cursor()
    # Users table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            username TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    # Expenses table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            note TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)
    conn.commit()
    conn.close()

def login_required(view):
    @wraps(view)
    def wrapped_view(**kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(**kwargs)
    return wrapped_view

app = create_app()

@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if not email or not username or not password:
            return render_template("register.html", error="All fields are required.")
        password_hash = generate_password_hash(password)
        try:
            conn = get_db(app.config["DATABASE"])
            cur = conn.cursor()
            cur.execute("INSERT INTO users (email, username, password_hash) VALUES (?, ?, ?)", 
                        (email, username, password_hash))
            conn.commit()
            conn.close()
            return redirect(url_for("login", msg="Account created. Please login."))
        except sqlite3.IntegrityError:
            return render_template("register.html", error="Email already registered.")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        conn = get_db(app.config["DATABASE"])
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cur.fetchone()
        conn.close()
        if not user or not check_password_hash(user["password_hash"], password):
            return render_template("login.html", error="Invalid email or password.")
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        return redirect(url_for("dashboard"))
    return render_template("login.html", msg=request.args.get("msg", ""))

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login", msg="Logged out successfully."))

@app.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html", username=session.get("username"))

# --- API endpoints for AJAX ---

@app.route("/api/expenses", methods=["GET"])
def get_expenses():
    if "user_id" not in session:
        return redirect(url_for("login"))
    user_id = session["user_id"]
    start = request.args.get("from")
    end = request.args.get("to")
    category = request.args.get("category")
    q = "SELECT id, date, category, amount, note FROM expenses WHERE user_id = ?"
    params = [user_id]
    if start:
        q += " AND date >= ?"
        params.append(start)
    if end:
        q += " AND date <= ?"
        params.append(end)
    if category and category != "All":
        q += " AND category = ?"
        params.append(category)
    q += " ORDER BY date DESC, id DESC"
    conn = get_db(app.config["DATABASE"])
    cur = conn.cursor()
    cur.execute(q, params)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return jsonify(rows)

@app.route("/api/expense", methods=["POST"])
def add_expense():
    if "user_id" not in session:
        return redirect(url_for("login"))
    data = request.get_json() or {}
    date_str = data.get("date")
    category = data.get("category", "").strip()
    amount = data.get("amount")
    note = data.get("note", "").strip()
    # Basic validation
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except Exception:
        return jsonify({"error": "Invalid date format. Use YYYY-MM-DD."}), 400
    try:
        amount = float(amount)
    except Exception:
        return jsonify({"error": "Amount must be a number."}), 400
    if not category:
        return jsonify({"error": "Category is required."}), 400
    conn = get_db(app.config["DATABASE"])
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO expenses (user_id, date, category, amount, note) VALUES (?, ?, ?, ?, ?)
    """, (session["user_id"], date_str, category, amount, note))
    conn.commit()
    conn.close()
    return jsonify({"status": "ok"})

@app.route("/api/summary", methods=["GET"])
def summary():
    if "user_id" not in session:
        return redirect(url_for("login"))
    user_id = session["user_id"]
    conn = get_db(app.config["DATABASE"])
    cur = conn.cursor()
    # Category breakdown
    cur.execute("""
        SELECT category, ROUND(SUM(amount),2) as total 
        FROM expenses 
        WHERE user_id = ? 
        GROUP BY category
        ORDER BY total DESC
    """, (user_id,))
    by_category = [{"category": r["category"], "total": r["total"]} for r in cur.fetchall()]

    # Monthly trend (YYYY-MM)
    cur.execute("""
        SELECT substr(date,1,7) as month, ROUND(SUM(amount),2) as total
        FROM expenses
        WHERE user_id = ?
        GROUP BY month
        ORDER BY month ASC
    """, (user_id,))
    by_month = [{"month": r["month"], "total": r["total"]} for r in cur.fetchall()]

    conn.close()
    return jsonify({"by_category": by_category, "by_month": by_month})

@app.route("/export.csv", methods=["GET"])
def export_csv():
    if "user_id" not in session:
        return redirect(url_for("login"))
    user_id = session["user_id"]
    conn = get_db(app.config["DATABASE"])
    cur = conn.cursor()
    cur.execute("""
        SELECT date, category, amount, note
        FROM expenses
        WHERE user_id = ?
        ORDER BY date ASC, id ASC
    """, (user_id,))
    rows = cur.fetchall()
    conn.close()
    # Create CSV in-memory
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["date", "category", "amount", "note"])
    for r in rows:
        writer.writerow([r["date"], r["category"], r["amount"], r["note"] or ""])
    mem = io.BytesIO(output.getvalue().encode("utf-8"))
    filename = f"expenses_{date.today().isoformat()}.csv"
    return send_file(mem, mimetype="text/csv", as_attachment=True, download_name=filename)

if __name__ == "__main__":
    # Run the dev server
    app.run(debug=True)
