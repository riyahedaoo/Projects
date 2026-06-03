from langgraph.graph import StateGraph, END
from graph_state import GraphState
from nodes import (
    ingest_resume,
    collect_preferences,
    build_candidate_profile,
    retrieve_jobs,
    rank_and_explain
)

graph = StateGraph(GraphState)

graph.add_node("ingest_resume", ingest_resume)
graph.add_node("collect_preferences", collect_preferences)
graph.add_node("build_candidate_profile", build_candidate_profile)
graph.add_node("retrieve_jobs", retrieve_jobs)
graph.add_node("rank_and_explain", rank_and_explain)

graph.set_entry_point("ingest_resume")

graph.add_edge("ingest_resume", "collect_preferences")
graph.add_edge("collect_preferences", "build_candidate_profile")
graph.add_edge("build_candidate_profile", "retrieve_jobs")
graph.add_edge("retrieve_jobs", "rank_and_explain")
graph.add_edge("rank_and_explain", END)

job_graph = graph.compile()
