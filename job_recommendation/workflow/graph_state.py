from typing import TypedDict, Optional, List

class GraphState(TypedDict):
    user_id: str
    resume_id: Optional[str]

    resume_uploaded: bool
    preferences_provided: bool
    profile_ready: bool

    top_k: int
    job_ids: Optional[List[str]]
