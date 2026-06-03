# mcp_server/store.py

class MCPStore:
    def __init__(self):
        self._store = {}

    def put(self, resource_type: str, resource_id: str, data: dict):
        if resource_type not in self._store:
            self._store[resource_type] = {}
        self._store[resource_type][resource_id] = data

    def get(self, resource_type: str, resource_id: str):
        return self._store.get(resource_type, {}).get(resource_id)

    def list(self, resource_type: str):
        return list(self._store.get(resource_type, {}).keys())


mcp_store = MCPStore()
