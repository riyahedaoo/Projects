# mcp_server/resources.py

from store import mcp_store

def put_resource(resource_type: str, resource_id: str, payload: dict):
    mcp_store.put(resource_type, resource_id, payload)
    return {"status": "ok"}

def get_resource(resource_type: str, resource_id: str):
    data = mcp_store.get(resource_type, resource_id)
    if not data:
        return {"error": "not_found"}
    return data

def list_resources(resource_type: str):
    return mcp_store.list(resource_type)
