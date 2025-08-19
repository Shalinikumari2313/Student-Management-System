import sqlite3
import pandas as pd
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# -----------------------------
# Step 1: Connect to Database
# -----------------------------
conn = sqlite3.connect("student_results.db")
cur = conn.cursor()

# Create tables
cur.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    roll_no TEXT UNIQUE,
    class TEXT
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS marks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    subject TEXT,
    marks REAL,
    FOREIGN KEY(student_id) REFERENCES students(id)
)
""")
conn.commit()

# -----------------------------
# Step 2: Insert Student
# -----------------------------
def add_student(name, roll_no, class_name):
    cur.execute("INSERT INTO students (name, roll_no, class) VALUES (?, ?, ?)", 
                (name, roll_no, class_name))
    conn.commit()

def add_marks(roll_no, subject, marks):
    cur.execute("SELECT id FROM students WHERE roll_no = ?", (roll_no,))
    student = cur.fetchone()
    if student:
        cur.execute("INSERT INTO marks (student_id, subject, marks) VALUES (?, ?, ?)", 
                    (student[0], subject, marks))
        conn.commit()
    else:
        print("❌ Student not found!")

# -----------------------------
# Step 3: Calculate GPA/CGPA
# -----------------------------
def calculate_gpa(roll_no):
    cur.execute("SELECT id FROM students WHERE roll_no=?", (roll_no,))
    student = cur.fetchone()
    if student:
        cur.execute("SELECT AVG(marks) FROM marks WHERE student_id=?", (student[0],))
        avg_marks = cur.fetchone()[0]
        gpa = round(avg_marks/10, 2) if avg_marks else 0
        return gpa
    return None

# -----------------------------
# Step 4: Top 5 Students in Subject
# -----------------------------
def top_students(subject):
    cur.execute("""
    SELECT s.name, s.roll_no, m.marks 
    FROM students s 
    JOIN marks m ON s.id = m.student_id 
    WHERE m.subject = ?
    ORDER BY m.marks DESC LIMIT 5
    """, (subject,))
    return cur.fetchall()

# -----------------------------
# Step 5: Export Report Card
# -----------------------------
def export_report_card(roll_no):
    cur.execute("SELECT * FROM students WHERE roll_no=?", (roll_no,))
    student = cur.fetchone()
    if not student:
        print("❌ Student not found!")
        return

    student_id, name, roll_no, class_name = student

    cur.execute("SELECT subject, marks FROM marks WHERE student_id=?", (student_id,))
    subjects = cur.fetchall()

    # Save as CSV
    df = pd.DataFrame(subjects, columns=["Subject", "Marks"])
    df.to_csv(f"{roll_no}_report.csv", index=False)

    # Save as PDF
    pdf = canvas.Canvas(f"{roll_no}_report.pdf", pagesize=letter)
    pdf.setFont("Helvetica", 12)
    pdf.drawString(100, 750, f"Report Card - {name} ({roll_no}) - Class {class_name}")
    
    y = 700
    for sub, mark in subjects:
        pdf.drawString(100, y, f"{sub}: {mark}")
        y -= 20

    gpa = calculate_gpa(roll_no)
    pdf.drawString(100, y-20, f"GPA: {gpa}")
    pdf.save()
    print(f"✅ Report card saved as {roll_no}_report.csv and {roll_no}_report.pdf")

# -----------------------------
# Demo Usage
# -----------------------------
# Add students
add_student("Shalini Kumari", "101", "CSE-5")
add_student("Rahul Singh", "102", "CSE-5")

# Add marks
add_marks("101", "Math", 87)
add_marks("101", "DBMS", 92)
add_marks("102", "Math", 95)
add_marks("102", "DBMS", 85)

# Calculate GPA
print("GPA of 101:", calculate_gpa("101"))

# Top 5 students in DBMS
print("Top students in DBMS:", top_students("DBMS"))

# Export report card
export_report_card("101")
