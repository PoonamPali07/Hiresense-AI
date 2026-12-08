
import sqlite3
import os
import json
# Get the main project directory
BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

# Database file location
DATABASE_PATH = os.path.join(
    BASE_DIR,
    "resume_screening.db"
)


# Create database connection
def get_connection():

    connection = sqlite3.connect(DATABASE_PATH)

    return connection

# Create candidate results table
def create_table():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidates (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            resume_filename TEXT NOT NULL,

            email TEXT,

            phone TEXT,

            skills TEXT,

            job_description TEXT NOT NULL,

            text_similarity REAL,

            skill_score REAL,

            overall_match REAL,

            matched_skills TEXT,

            missing_skills TEXT,

            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
    """)

    connection.commit()

    connection.close()

# Save candidate information in database


def save_candidate(data):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO candidates (
            resume_filename,
            email,
            phone,
            skills,
            job_description,
            text_similarity,
            skill_score,
            overall_match,
            matched_skills,
            missing_skills
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["resume_filename"],
        data["email"],
        data["phone"],
        json.dumps(data["skills"]),
        data["job_description"],
        data["text_similarity"],
        data["skill_score"],
        data["overall_match"],
        json.dumps(data["matched_skills"]),
        json.dumps(data["missing_skills"])
    ))

    connection.commit()

    candidate_id = cursor.lastrowid

    connection.close()

    return candidate_id
