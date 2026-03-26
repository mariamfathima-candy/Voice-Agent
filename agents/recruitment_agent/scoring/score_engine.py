def score_candidate(call_row: dict) -> int:
    score = 0

    # ---------- Employment ----------
    status = call_row.get("employment_status")
    if status in ("employed", "self_employed"):
        score += 10
    elif status == "student":
        score += 5

    # ---------- Total Experience ----------
    total_exp = call_row.get("total_experience") or 0
    score += min(total_exp * 5, 25)

    # ---------- Relevant Experience ----------
    relevant_exp = call_row.get("relevant_experience") or 0
    score += min(relevant_exp * 10, 30)

    # ---------- Justification ----------
    justification = call_row.get("relevant_justification")
    if justification:
        score += min(len(justification.split()) // 5, 15)

    # ---------- Notice Period ----------
    notice = call_row.get("notice_period_days")
    if notice == 0:
        score += 10
    elif notice and notice <= 30:
        score += 7
    elif notice and notice <= 60:
        score += 4

    # ---------- CTC Alignment ----------
    current_ctc = call_row.get("current_ctc_lpa")
    expected_ctc = call_row.get("expected_ctc_lpa")

    if current_ctc and expected_ctc:
        if expected_ctc <= current_ctc * 1.5:
            score += 10
        else:
            score += 5

    return min(score, 100)
