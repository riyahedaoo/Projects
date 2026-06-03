from langgraph.graph import StateGraph
from typing import TypedDict, List

from llm.skill_extraction import extract_skills
from llm.preference_parser import parse_preferences
from job_search.job_retriever import retrieve_jobs
from job_search.gap_analysis import gap_analysis


class JobState(TypedDict):
    resume_text: str
    preference_text: str
    user_skills: dict
    preferences: dict
    jobs: List[dict]
    final_results: List[dict]


def skill_node(state):
    state["user_skills"] = extract_skills(state["resume_text"])
    return state


def preference_node(state):
    state["preferences"] = parse_preferences(state["preference_text"])
    return state


def retrieve_node(state):
    user_skills = state["user_skills"]
    
    # Extract user's skill list for filtering
    all_user_skills = (
        user_skills.get("core_skills", []) +
        user_skills.get("frameworks", []) +
        user_skills.get("tools", [])
    )
    
    # Get experience and seniority from extracted skills
    user_experience = user_skills.get("years_experience")
    user_seniority = [user_skills.get("seniority")] if user_skills.get("seniority") else None
    
    state["jobs"] = retrieve_jobs(
        user_profile_text=state["resume_text"],
        top_k=20,
        user_experience=user_experience,
        user_seniority=user_seniority,
        user_skills=all_user_skills
    )
    return state


def gap_node(state):
    final = []
    user_skills = state["user_skills"]
    
    for job in state["jobs"]:
        # Use job skills directly (now populated in metadata)
        job_skills = {
            "core_skills": job.get("skills", []),
            "frameworks": [],
            "tools": []
        }
        gap = gap_analysis(user_skills, job_skills)
        job["gap_analysis"] = gap
        final.append(job)

    # Sort by skill match score
    final.sort(key=lambda x: x["gap_analysis"]["skill_match_score"], reverse=True)
    state["final_results"] = final
    return state


graph = StateGraph(JobState)
graph.add_node("skills", skill_node)
graph.add_node("preferences", preference_node)
graph.add_node("retrieve", retrieve_node)
graph.add_node("gap", gap_node)

graph.set_entry_point("skills")
graph.add_edge("skills", "preferences")
graph.add_edge("preferences", "retrieve")
graph.add_edge("retrieve", "gap")
graph.set_finish_point("gap")
 
job_graph = graph.compile()
