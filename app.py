from flask import Flask, render_template, request, redirect,session
import sqlite3
from datetime import datetime
import csv
from flask import Response
from flask import session,url_for
app = Flask(__name__)
app.secret_key = "supersecretkey"

DATABASE = "database.db"

# ---------------------------
# Create table if not exists
# ---------------------------
def init_db():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            rating INTEGER,
            comments TEXT,
            date_submitted TEXT
        )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------------------
# Home Page
# ---------------------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------------------------
# Submit Feedback (POST)
# ---------------------------
@app.route("/submit-feedback", methods=["POST"])
def submit_feedback():
    name = request.form["name"]
    email = request.form["email"]
    rating = request.form["rating"]
    comments = request.form["comments"]
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO feedback (name, email, rating, comments, date_submitted)
        VALUES (?, ?, ?, ?, ?)
    """, (name, email, rating, comments, date))

    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "1234":
            session["admin"] = True
            return redirect("/admin-dashboard")
        else:
            return "Invalid Credentials"

    return render_template("login.html")

# ---------------------------
# Admin Dashboard
# ---------------------------
@app.route("/admin-dashboard")
def admin_dashboard():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM feedback")
    data = cursor.fetchall()

    cursor.execute("SELECT COUNT(*) FROM feedback")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(rating) FROM feedback")
    avg = cursor.fetchone()[0]

    conn.close()
    if "admin" not in session:
        return redirect("/admin-login")

    return render_template("admin.html", data=data, total=total, avg=avg)

# ---------------------------
# Export CSV
# ---------------------------
@app.route("/export-csv")
def export_csv():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM feedback")
    data = cursor.fetchall()
    conn.close()

    def generate():
        yield "ID,Name,Email,Rating,Comments,Date\n"
        for row in data:
            yield f"{row[0]},{row[1]},{row[2]},{row[3]},{row[4]},{row[5]}\n"

    return Response(generate(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment;filename=feedback.csv"})


if __name__ == "__main__":
    app.run(debug=True)