from fastapi import FastAPI, HTTPException

from app.database import get_connection

app = FastAPI(title="University API")


@app.get("/")
def home():
    return {"message": "University API is running"}


@app.get("/students/{student_id}")
def get_student(student_id: int):
    conn = get_connection()
    try:
        row = conn.cursor().execute(
            """
            SELECT s.id, s.name, d.name
            FROM students s
            JOIN departments d ON d.id = s.department_id
            WHERE s.id = ?
            """,
            student_id,
        ).fetchone()
    finally:
        conn.close()

    if row is None:
        raise HTTPException(status_code=404, detail="Student not found")

    return {"id": row[0], "name": row[1], "department": row[2]}


@app.get("/students/{student_id}/courses")
def get_student_courses(student_id: int):
    get_student(student_id)  # raises 404 if the student doesn't exist

    conn = get_connection()
    try:
        rows = conn.cursor().execute(
            """
            SELECT c.code, c.name, c.credit_hours, s.name, e.score, g.letter
            FROM enrollments e
            JOIN courses c ON c.id = e.course_id
            JOIN semesters s ON s.id = e.semester_id
            OUTER APPLY (
                SELECT TOP 1 letter
                FROM grade_scale
                WHERE min_score <= e.score
                ORDER BY min_score DESC
            ) g
            WHERE e.student_id = ?
            ORDER BY s.start_date, c.code
            """,
            student_id,
        ).fetchall()
    finally:
        conn.close()

    return [
        {
            "code": row[0],
            "course": row[1],
            "credit_hours": row[2],
            "semester": row[3],
            "score": row[4],
            "letter": row[5],
        }
        for row in rows
    ]