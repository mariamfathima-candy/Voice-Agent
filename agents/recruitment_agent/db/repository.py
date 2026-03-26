import sqlite3
from agents.recruitment_agent.db.models import DB_PATH


def upsert_call(
    call_id,
    candidate_phone=None,
    call_outcome=None,
    callback_time=None,
    interested=None,

    employment_status=None,
    current_company=None,
    current_role=None,

    total_experience=None,
    relevant_experience=None,
    relevant_justification=None,

    tech_stack_used=None,
    tech_stack_rating=None,

    notice_period_days=None,
    current_ctc_lpa=None,
    expected_ctc_lpa=None,

    candidate_score=None,
):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO calls (
        call_id,
        candidate_phone,
        call_outcome,
        callback_time,
        interested,

        employment_status,
        current_company,
        current_role,

        total_experience,
        relevant_experience,
        relevant_justification,

        tech_stack_used,
        tech_stack_rating,

        notice_period_days,
        current_ctc_lpa,
        expected_ctc_lpa,

        candidate_score
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(call_id) DO UPDATE SET
        candidate_phone = COALESCE(excluded.candidate_phone, candidate_phone),
        call_outcome = COALESCE(excluded.call_outcome, call_outcome),
        callback_time = COALESCE(excluded.callback_time, callback_time),
        interested = COALESCE(excluded.interested, interested),

        employment_status = COALESCE(excluded.employment_status, employment_status),
        current_company = COALESCE(excluded.current_company, current_company),
        current_role = COALESCE(excluded.current_role, current_role),

        total_experience = COALESCE(excluded.total_experience, total_experience),
        relevant_experience = COALESCE(excluded.relevant_experience, relevant_experience),
        relevant_justification = COALESCE(excluded.relevant_justification, relevant_justification),

        tech_stack_used = COALESCE(excluded.tech_stack_used, tech_stack_used),
        tech_stack_rating = COALESCE(excluded.tech_stack_rating, tech_stack_rating),

        notice_period_days = COALESCE(excluded.notice_period_days, notice_period_days),
        current_ctc_lpa = COALESCE(excluded.current_ctc_lpa, current_ctc_lpa),
        expected_ctc_lpa = COALESCE(excluded.expected_ctc_lpa, expected_ctc_lpa),

        candidate_score = COALESCE(excluded.candidate_score, candidate_score)
    """, (
        call_id,
        candidate_phone,
        call_outcome,
        callback_time,
        interested,

        employment_status,
        current_company,
        current_role,

        total_experience,
        relevant_experience,
        relevant_justification,

        tech_stack_used,
        tech_stack_rating,

        notice_period_days,
        current_ctc_lpa,
        expected_ctc_lpa,

        candidate_score
    ))

    conn.commit()
    conn.close()


def get_call_by_id(call_id):
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM calls WHERE call_id = ?",
        (call_id,)
    )

    row = cursor.fetchone()
    conn.close()

    return dict(row) if row else None
