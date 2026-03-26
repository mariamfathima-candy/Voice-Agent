import sqlite3

DB_PATH = "recruitment_calls.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS calls (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        call_id TEXT UNIQUE,

        candidate_phone TEXT,
        call_outcome TEXT,
        callback_time TEXT,
        interested TEXT,

        employment_status TEXT,

        -- ✅ NEW EMPLOYMENT DETAILS
        current_company TEXT,
        current_role TEXT,

        total_experience REAL,
        relevant_experience REAL,
        relevant_justification TEXT,

        tech_stack_used TEXT,
        tech_stack_rating INTEGER,

        notice_period_days INTEGER,
        current_ctc_lpa REAL,
        expected_ctc_lpa REAL,

        candidate_score INTEGER,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    conn.commit()
    conn.close()
