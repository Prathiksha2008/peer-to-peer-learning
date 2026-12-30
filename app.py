import os
import secrets

import mysql.connector
from flask import Flask, redirect, request, session
from werkzeug.security import check_password_hash, generate_password_hash

# Set DB_USER and DB_PASSWORD as environment variables. Do not type a password here.
DB = {
    "host": os.getenv("DB_HOST", "localhost"),
    "user": os.getenv("DB_USER", "root"),
    "password": os.getenv("DB_PASSWORD", ""),
    "database": "p2p_learning",
}

app = Flask(__name__, static_folder="frontend", static_url_path="")
app.secret_key = os.getenv("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

# course code -> confirmation page
COURSES = {
    "python": "/confirmpython.html",
    "web": "/confirmweb.html",
    "data": "/confirmdata.html",
}


def query(sql, values, fetch=False):
    """Run one SQL statement. Values are passed separately to block SQL injection."""
    db = mysql.connector.connect(**DB)
    try:
        cursor = db.cursor(dictionary=True)
        cursor.execute(sql, values)
        if fetch:
            return cursor.fetchone()
        db.commit()
    finally:
        db.close()


def field(name, limit=100):
    """Read a form value, trimmed and cut to the column size."""
    return request.form.get(name, "").strip()[:limit]


@app.get("/")
def index():
    return redirect("/signin.html")


@app.post("/signup")
def signup():
    name, email = field("name"), field("email", 150).lower()
    password = request.form.get("password", "")
    if not name or not email or len(password) < 8:
        return redirect("/signup.html?error=Fill+every+field.+Password+needs+8%2B+characters.")
    try:
        query("INSERT INTO users (name, email, password_hash) VALUES (%s, %s, %s)",
              (name, email, generate_password_hash(password)))
    except mysql.connector.IntegrityError:
        return redirect("/signup.html?error=That+email+is+already+registered.")
    return redirect("/signin.html?ok=Account+created.+Please+sign+in.")


@app.post("/signin")
def signin():
    user = query("SELECT * FROM users WHERE email = %s",
                 (field("email", 150).lower(),), fetch=True)
    if not user or not check_password_hash(user["password_hash"], request.form.get("password", "")):
        return redirect("/signin.html?error=Wrong+email+or+password.")
    session["user_id"] = user["id"]
    return redirect("/home.html")


@app.post("/enroll")
def enroll():
    name, email = field("name"), field("email", 150).lower()
    course, experience = field("course", 20), field("experience", 20)
    if not name or not email or course not in COURSES:
        return redirect("/web17.html")
    # Joining the same course again just updates the details
    query("""INSERT INTO enrollments (name, email, course, experience)
             VALUES (%s, %s, %s, %s)
             ON DUPLICATE KEY UPDATE name = VALUES(name), experience = VALUES(experience)""",
          (name, email, course, experience))
    return redirect(COURSES[course])


@app.post("/mentor")
def mentor():
    name, email = field("name"), field("email", 150).lower()
    if not name or not email:
        return redirect("/joinmentor.html")
    query("""INSERT INTO mentors (name, email, experience) VALUES (%s, %s, %s)
             ON DUPLICATE KEY UPDATE name = VALUES(name), experience = VALUES(experience)""",
          (name, email, field("experience", 20)))
    return redirect("/confirmasmentor.html")


@app.post("/contact")
def contact():
    name, email = field("name"), field("email", 150)
    if not name or not email:
        return redirect("/contact.html?error=Name+and+email+are+required.")
    query("INSERT INTO messages (name, email, message) VALUES (%s, %s, %s)",
          (name, email, field("message", 2000)))
    return redirect("/contact.html?ok=Message+sent.+Thank+you!")


if __name__ == "__main__":
    app.run(port=5000)
