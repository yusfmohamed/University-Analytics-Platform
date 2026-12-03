-- University database schema (run once, on an empty database)
USE university;
GO

CREATE TABLE departments (
    id INT IDENTITY PRIMARY KEY,
    name NVARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE students (
    id INT IDENTITY PRIMARY KEY,
    name NVARCHAR(150) NOT NULL,
    department_id INT NOT NULL REFERENCES departments(id),
    enrollment_year SMALLINT NOT NULL
);

CREATE TABLE courses (
    id INT IDENTITY PRIMARY KEY,
    code VARCHAR(20) NOT NULL UNIQUE,
    name NVARCHAR(150) NOT NULL,
    credit_hours TINYINT NOT NULL CHECK (credit_hours BETWEEN 1 AND 6),
    department_id INT NOT NULL REFERENCES departments(id)
);

CREATE TABLE prerequisites (
    course_id INT NOT NULL REFERENCES courses(id),
    required_course_id INT NOT NULL REFERENCES courses(id),
    PRIMARY KEY (course_id, required_course_id),
    CHECK (course_id <> required_course_id)
);

CREATE TABLE semesters (
    id INT IDENTITY PRIMARY KEY,
    name NVARCHAR(50) NOT NULL UNIQUE,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    CHECK (end_date > start_date)
);

-- Example scale: replace with your university's rules
CREATE TABLE grade_scale (
    letter VARCHAR(2) PRIMARY KEY,
    min_score DECIMAL(5,2) NOT NULL UNIQUE,
    points DECIMAL(3,2) NOT NULL
);

CREATE TABLE enrollments (
    id INT IDENTITY PRIMARY KEY,
    student_id INT NOT NULL REFERENCES students(id),
    course_id INT NOT NULL REFERENCES courses(id),
    semester_id INT NOT NULL REFERENCES semesters(id),
    score DECIMAL(5,2) NULL CHECK (score BETWEEN 0 AND 100), -- NULL = not graded yet
    updated_at DATETIME2 NOT NULL DEFAULT SYSUTCDATETIME(),
    UNIQUE (student_id, course_id, semester_id)
);

INSERT INTO grade_scale (letter, min_score, points)
VALUES ('A', 90, 4), ('B', 80, 3), ('C', 70, 2), ('D', 60, 1), ('F', 0, 0);
GO

-- Keeps updated_at current, used later for incremental loading
CREATE TRIGGER trg_enrollments_updated ON enrollments AFTER UPDATE AS
BEGIN
    SET NOCOUNT ON;
    UPDATE e SET updated_at = SYSUTCDATETIME()
    FROM enrollments e
    JOIN inserted i ON e.id = i.id;
END;
GO