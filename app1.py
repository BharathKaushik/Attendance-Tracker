from flask import Flask, render_template, request, redirect
import mysql.connector
from datetime import date

app = Flask(__name__)

# ------------- MySQL Connection --------------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="123456",   # <-- Change this
)
cursor = conn.cursor()

cursor.execute("CREATE DATABASE IF NOT EXISTS attendance_db")
cursor.execute("USE attendance_db")

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT,
    date DATE,
    status ENUM('Present', 'Absent') NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(id)
)
""")
conn.commit()

# ---------------- Routes ----------------

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/add_student", methods=["POST"])
def add_student():
    name = request.form["name"]
    cursor.execute("INSERT INTO students (name) VALUES (%s)", (name,))
    conn.commit()
    return redirect("/")

@app.route("/mark_attendance", methods=["POST"])
def mark_attendance():
    student_id = request.form["student_id"]
    status = request.form["status"]
    today = date.today()

    cursor.execute(
        "INSERT INTO attendance (student_id, date, status) VALUES (%s, %s, %s)",
        (student_id, today, status)
    )
    conn.commit()
    return redirect("/")

@app.route("/view")
def view_records():
    cursor.execute("""
        SELECT s.id, s.name, a.date, a.status
        FROM students s
        JOIN attendance a ON s.id = a.student_id
        ORDER BY a.date DESC
    """)
    records = cursor.fetchall()
    return render_template("view.html", records=records)

# ---------------- Run App ----------------
if __name__ == "__main__":
    app.run(debug=True)
