# mcp_server/schemas.py

ResumeContextSchema = {
    "resume_id": str,
    "raw_text": str,
    "extracted": {
        "skills": list,
        "roles": list,
        "experience_years": int,
        "domains": list,
        "education": dict
    }
}

UserPreferencesSchema = {
    "user_id": str,
    "preferred_locations": list,
    "ctc_min": int | None,
    "ctc_max": int | None,
    "job_type": str,
    "remote_ok": bool
}

CandidateProfileSchema = {
    "user_id": str,
    "primary_role": str,
    "seniority": str,
    "total_experience": int,
    "core_skills": list,
    "secondary_skills": list,
    "domains": list,
    "constraints": dict
}
