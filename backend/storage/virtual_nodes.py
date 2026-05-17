import json
import uuid
import os
from typing import List, Optional
from backend.models.node import Node, VirtualNodeCreate, VirtualNodeUpdate
from backend.config import settings

_store: Optional[List[dict]] = None


def _load() -> List[dict]:
    global _store
    if _store is not None:
        return _store
    path = settings.virtual_nodes_file
    if os.path.exists(path):
        with open(path, "r") as f:
            _store = json.load(f)
    else:
        _store = []
    return _store


def _save(nodes: List[dict]) -> None:
    global _store
    _store = nodes
    path = settings.virtual_nodes_file
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(nodes, f, indent=2)


def list_virtual_nodes() -> List[Node]:
    return [Node(**n) for n in _load()]


def get_virtual_node(node_id: str) -> Optional[Node]:
    for n in _load():
        if n["id"] == node_id:
            return Node(**n)
    return None


def create_virtual_node(data: VirtualNodeCreate) -> Node:
    nodes = _load()
    node = Node(
        id=str(uuid.uuid4()),
        is_virtual=True,
        **data.model_dump(),
    )
    nodes.append(node.model_dump())
    _save(nodes)
    return node


def update_virtual_node(node_id: str, data: VirtualNodeUpdate) -> Optional[Node]:
    nodes = _load()
    for i, n in enumerate(nodes):
        if n["id"] == node_id:
            updates = {k: v for k, v in data.model_dump().items() if v is not None}
            nodes[i].update(updates)
            _save(nodes)
            return Node(**nodes[i])
    return None


def delete_virtual_node(node_id: str) -> bool:
    nodes = _load()
    new_nodes = [n for n in nodes if n["id"] != node_id]
    if len(new_nodes) == len(nodes):
        return False
    _save(new_nodes)
    return True
