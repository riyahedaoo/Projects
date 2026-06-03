def ingest_resume(state: GraphState) -> GraphState:
    """
    Assumes resume already parsed by Streamlit upload handler
    and stored in MCP before graph execution.
    """
    if not state.get("resume_id"):
        raise ValueError("resume_id missing")

    state["resume_uploaded"] = True
    return state


def collect_preferences(state: GraphState) -> GraphState:
    """
    Preferences already written to MCP by Streamlit (optional).
    """
    prefs = mcp.get("user_preferences", state["user_id"])

    state["preferences_provided"] = prefs is not None
    return state


def build_candidate_profile(state: GraphState) -> GraphState:
    resume = mcp.get("resume_context", state["resume_id"])
    prefs = mcp.get("user_preferences", state["user_id"])

    extracted = resume["extracted"]

    profile = {
        "user_id": state["user_id"],
        "primary_role": extracted["roles"][0],
        "total_experience": extracted["experience_years"],
        "seniority": (
            "Junior" if extracted["experience_years"] < 2
            else "Mid" if extracted["experience_years"] < 5
            else "Senior"
        ),
        "core_skills": extracted["skills"],
        "secondary_skills": [],
        "domains": extracted["domains"],
        "constraints": {
            "locations": prefs.get("preferred_locations") if prefs else ["Remote"],
            "ctc_range": [
                prefs.get("ctc_min"),
                prefs.get("ctc_max")
            ] if prefs else [None, None]
        }
    }

    mcp.put("candidate_profile", state["user_id"], profile)
    state["profile_ready"] = True
    return state


def retrieve_jobs(state: GraphState) -> GraphState:
    """
    Will later:
    - Hard filter jobs
    - Query FAISS
    """
    # placeholder
    state["job_ids"] = []
    return state


def rank_and_explain(state: GraphState) -> GraphState:
    """
    Will later:
    - Compute match scores
    - Generate explanations
    """
    return state
