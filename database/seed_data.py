"""Fill the university database with FAKE data."""
import os
import random
from datetime import date

import pyodbc
from dotenv import load_dotenv
from faker import Faker

SEED = 42           # same seed + same package versions = same data
STUDENT_COUNT = 500
PASS_SCORE = 60     # must match the grade_scale table

DEPARTMENTS = {
    "CS": "Computer Science",
    "IS": "Information Systems",
    "SE": "Software Engineering",
    "AI": "Artificial Intelligence",
}


def connect():
    load_dotenv()
    return pyodbc.connect(
        "DRIVER={ODBC Driver 18 for SQL Server};"
        f"SERVER={os.environ['DB_SERVER']};"
        f"DATABASE={os.environ['DB_NAME']};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )


def insert_many(cursor, table, columns, rows):
    # table and column names come from this file only, values are parameters
    marks = ", ".join("?" for _ in columns)
    sql = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({marks})"
    cursor.executemany(sql, rows)


def fetch_ids(cursor, table, key):
    cursor.execute(f"SELECT {key}, id FROM {table}")
    return {row[0]: row[1] for row in cursor.fetchall()}


def build_semesters():
    semesters = []
    for year in range(2022, 2027):
        if year > 2022:
            semesters.append((f"Spring {year}", date(year, 2, 1), date(year, 6, 15)))
        semesters.append((f"Fall {year}", date(year, 9, 20), date(year + 1, 1, 20)))
    return semesters


def seed(cursor):
    fake = Faker()
    Faker.seed(SEED)
    random.seed(SEED)

    insert_many(cursor, "departments", ["name"], [(n,) for n in DEPARTMENTS.values()])
    dept_ids = fetch_ids(cursor, "departments", "name")

    # 4 levels x 10 courses for each department
    courses = []
    for prefix, dept_name in DEPARTMENTS.items():
        for level in range(1, 5):
            for number in range(1, 11):
                courses.append((
                    f"{prefix}{level}{number:02d}",
                    f"{dept_name} {level}{number:02d}",
                    random.choice([2, 3]),
                    dept_ids[dept_name],
                ))
    insert_many(cursor, "courses", ["code", "name", "credit_hours", "department_id"], courses)
    course_ids = fetch_ids(cursor, "courses", "code")

    # Each level 2-4 course requires the same number one level below
    required = {}
    for code in course_ids:
        prefix, level, number = code[:2], int(code[2]), code[3:]
        if level > 1:
            required[code] = f"{prefix}{level - 1}{number}"
    insert_many(
        cursor, "prerequisites", ["course_id", "required_course_id"],
        [(course_ids[c], course_ids[r]) for c, r in required.items()],
    )

    semesters = build_semesters()
    insert_many(cursor, "semesters", ["name", "start_date", "end_date"], semesters)
    semester_ids = fetch_ids(cursor, "semesters", "name")

    students = [
        (fake.name(), dept_ids[random.choice(list(DEPARTMENTS.values()))],
         random.randint(2022, 2026))
        for _ in range(STUDENT_COUNT)
    ]
    insert_many(cursor, "students", ["name", "department_id", "enrollment_year"], students)
    cursor.execute("SELECT id, department_id, enrollment_year FROM students ORDER BY id")
    saved_students = cursor.fetchall()

    prefix_by_dept = {dept_ids[name]: p for p, name in DEPARTMENTS.items()}
    difficulty = {code: random.uniform(-3, 10) for code in course_ids}
    current_semester = semesters[-1][0]  # still running, so no scores yet

    enrollments = []
    for student_id, dept_id, year in saved_students:
        ability = random.gauss(76, 10)
        passed = set()
        own_courses = sorted(
            (c for c in course_ids if c.startswith(prefix_by_dept[dept_id])),
            key=lambda c: c[2:],
        )
        start = [s[0] for s in semesters].index(f"Fall {year}")
        for name, _, _ in semesters[start:start + 8]:
            available = [
                c for c in own_courses
                if c not in passed and (c not in required or required[c] in passed)
            ]
            chosen = available[:random.randint(4, 6)]
            overload = max(0, len(chosen) - 5)
            newly_passed = []
            for code in chosen:
                score = None
                if name != current_semester:
                    raw = ability - difficulty[code] - 4 * overload + random.gauss(0, 8)
                    score = round(min(100.0, max(0.0, raw)), 2)
                    if score >= PASS_SCORE:
                        newly_passed.append(code)
                enrollments.append(
                    (student_id, course_ids[code], semester_ids[name], score)
                )
            passed.update(newly_passed)  # counts from the next semester

    insert_many(
        cursor, "enrollments",
        ["student_id", "course_id", "semester_id", "score"], enrollments,
    )
    return len(saved_students), len(enrollments)


def main():
    conn = connect()  # autocommit is off: all or nothing
    try:
        cursor = conn.cursor()
        cursor.fast_executemany = True
        if cursor.execute("SELECT COUNT(*) FROM departments").fetchone()[0]:
            print("Database already has data. Nothing was inserted.")
            return
        student_count, enrollment_count = seed(cursor)
        conn.commit()
        print(f"Inserted {student_count} students and {enrollment_count} enrollments.")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()