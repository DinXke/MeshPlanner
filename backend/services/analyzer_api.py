import httpx
import time
from typing import List, Optional
from backend.models.node import Node
from backend.config import settings

_cache: dict = {"nodes": None, "timestamp": 0.0}


def _is_cache_valid() -> bool:
    return (
        _cache["nodes"] is not None
        and time.time() - _cache["timestamp"] < settings.cache_ttl_seconds
    )


async def fetch_nodes() -> List[Node]:
    if _is_cache_valid():
        return _cache["nodes"]

    async with httpx.AsyncClient(timeout=10.0) as client:
        resp = await client.get(f"{settings.analyzer_api_url}/api/nodes")
        resp.raise_for_status()
        data = resp.json()

    raw_nodes = data.get("nodes", [])
    nodes = []
    for n in raw_nodes:
        if n.get("lat") is None or n.get("lon") is None:
            continue
        nodes.append(
            Node(
                id=n.get("public_key", n.get("name", "unknown")),
                name=n.get("name", "Unknown"),
                lat=n["lat"],
                lon=n["lon"],
                role=n.get("role"),
                last_seen=n.get("last_seen"),
                relay_active=n.get("relay_active"),
                is_virtual=False,
            )
        )

    _cache["nodes"] = nodes
    _cache["timestamp"] = time.time()
    return nodes


async def get_node_by_id(node_id: str) -> Optional[Node]:
    nodes = await fetch_nodes()
    for node in nodes:
        if node.id == node_id:
            return node
    return None
