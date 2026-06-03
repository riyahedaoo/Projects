# mcp_server/tools.py

from resources import put_resource, get_resource

def put_resume_context(resume_id: str, payload: dict):
    return put_resource("resume_context", resume_id, payload)

def get_resume_context(resume_id: str):
    return get_resource("resume_context", resume_id)


def put_user_preferences(user_id: str, payload: dict):
    return put_resource("user_preferences", user_id, payload)

def get_user_preferences(user_id: str):
    return get_resource("user_preferences", user_id)


def put_candidate_profile(user_id: str, payload: dict):
    return put_resource("candidate_profile", user_id, payload)

def get_candidate_profile(user_id: str):
    return get_resource("candidate_profile", user_id)
