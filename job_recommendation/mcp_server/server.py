# mcp_server/server.py

from tools import (
    put_resume_context,
    get_resume_context,
    put_user_preferences,
    get_user_preferences,
    put_candidate_profile,
    get_candidate_profile
)

class MCPClient:
    def put(self, resource: str, resource_id: str, payload: dict):
        return globals()[f"put_{resource}"](resource_id, payload)

    def get(self, resource: str, resource_id: str):
        return globals()[f"get_{resource}"](resource_id)
