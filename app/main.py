from fastapi import FastAPI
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