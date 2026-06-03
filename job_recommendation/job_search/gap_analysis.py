def gap_analysis(user_skills: dict, job_skills: dict):
    user_set = set(
        user_skills["core_skills"]
        + user_skills["frameworks"]
        + user_skills["tools"]
    )

    required_set = set(job_skills["core_skills"])
    preferred_set = set(job_skills.get("frameworks", []))

    matched = list(user_set & required_set)
    missing = list(required_set - user_set)
    bonus = list(user_set & preferred_set)

    match_score = len(matched) / max(len(required_set), 1)

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "bonus_skills": bonus,
        "skill_match_score": round(match_score, 2)
    }
