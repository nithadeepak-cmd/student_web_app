#http://127.0.0.1:5000/
from flask import Flask, render_template, request, redirect
import sqlite3
import csv
from flask import send_file
from openpyxl import Workbook
import sqlite3

app = Flask(__name__)
DB_NAME = "school.db"

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    return conn

def get_all_students():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()
    conn.close()
    return data

@app.route("/")
def home():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()
    conn.close()
    return render_template("index.html", students=students)

@app.route("/add", methods=["POST"])
def add_student():
    name = request.form["name"]
    age = request.form["age"]
    city = request.form["city"]

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO students (name, age, city) VALUES (?, ?, ?)",
        (name, age, city)
    )
    conn.commit()
    conn.close()

    return redirect("/")

@app.route('/delete/<int:student_id>')
def delete_student(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id=?", (student_id,))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/edit/<int:student_id>')
def edit_student(student_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE id=?", (student_id,))
    student = cursor.fetchone()
    conn.close()
    return render_template("index.html", edit_student=student, students=get_all_students())

@app.route('/update/<int:student_id>', methods=['POST'])
def update_student(student_id):
    name = request.form['name']
    age = request.form['age']
    city = request.form['city']

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE students SET name=?, age=?, city=? WHERE id=?",
                   (name, age, city, student_id))
    conn.commit()
    conn.close()
    return redirect('/')

@app.route('/export/csv')
def export_csv():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    rows = cursor.fetchall()

    file_path = "students_export.csv"

    with open(file_path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(["ID", "Name", "Age", "City"])  # Header
        writer.writerows(rows)

    conn.close()
    return send_file(file_path, as_attachment=True)

@app.route('/export/excel')
def export_excel():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM students")
    rows = cursor.fetchall()

    wb = Workbook()
    ws = wb.active
    ws.title = "Students"

    ws.append(["ID", "Name", "Age", "City"])  # Header

    for row in rows:
        ws.append(row)

    file_path = "students_export.xlsx"
    wb.save(file_path)

    conn.close()
    return send_file(file_path, as_attachment=True)
    
if __name__ == "__main__":
    app.run()