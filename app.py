from flask import Flask, render_template, request, redirect, g
import sqlite3

app = Flask(__name__)

# DATABASE
def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect("database.db")
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(error=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

#  GRADE FUNCTION 
def grade_calc(marks):
    if marks >= 90:
        return "A+"
    elif marks >= 75:
        return "A"
    elif marks >= 60:
        return "B"
    elif marks >= 50:
        return "C"
    else:
        return "F"

#  HOME 
@app.route("/")
def index():
    return render_template("index.html")

# ADD STUDENT
@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        data = request.form

        try:
            marks_data = [(data[f"sub{i}"], int(data[f"mark{i}"])) for i in range(1, 7)]
        except ValueError:
            return "Error: All marks must be valid numbers.", 400

        total = sum(m[1] for m in marks_data)
        avg = total / 6
        final_grade = grade_calc(avg)

        db = get_db()
        cursor = db.execute("""
        INSERT INTO students (college, department, name, roll, total, average, grade)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (data["college"], data["department"], data["name"], data["roll"], total, avg, final_grade))
        
        student_id = cursor.lastrowid
        
        for subject, score in marks_data:
            db.execute("INSERT INTO marks (student_id, subject_name, score) VALUES (?, ?, ?)", (student_id, subject, score))

        db.commit()
        return redirect("/report")

    return render_template("add_student.html")

# LATEST REPORT 
@app.route("/report")
def report():
    db = get_db()
    student = db.execute(
        "SELECT * FROM students ORDER BY id DESC LIMIT 1"
    ).fetchone()

    marks = []
    if student:
        marks = db.execute("SELECT * FROM marks WHERE student_id = ?", (student['id'],)).fetchall()

    return render_template("report.html", student=student, marks=marks, grade_calc=grade_calc)

# SEARCH BY ROLL 
@app.route("/search", methods=["GET", "POST"])
def search():
    student = None
    marks = []

    if request.method == "POST":
        roll = request.form["roll"]

        db = get_db()
        student = db.execute(
            "SELECT * FROM students WHERE roll = ?",
            (roll,)
        ).fetchone()

        if student:
            marks = db.execute("SELECT * FROM marks WHERE student_id = ?", (student['id'],)).fetchall()

    return render_template("search.html", student=student, marks=marks, grade_calc=grade_calc)

#- RUN 
if __name__ == "__main__":
    app.run(debug=True)