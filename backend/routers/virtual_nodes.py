from fastapi import APIRouter, HTTPException
from typing import List
from backend.models.node import Node, VirtualNodeCreate, VirtualNodeUpdate
from backend.storage import virtual_nodes as store

router = APIRouter(prefix="/api/virtual-nodes", tags=["virtual-nodes"])


@router.get("", response_model=List[Node])
def get_virtual_nodes():
    return store.list_virtual_nodes()


@router.post("", response_model=Node, status_code=201)
def create_virtual_node(data: VirtualNodeCreate):
    return store.create_virtual_node(data)


@router.put("/{node_id}", response_model=Node)
def update_virtual_node(node_id: str, data: VirtualNodeUpdate):
    node = store.update_virtual_node(node_id, data)
    if not node:
        raise HTTPException(status_code=404, detail="Virtuele node niet gevonden")
    return node


@router.delete("/{node_id}", status_code=204)
def delete_virtual_node(node_id: str):
    if not store.delete_virtual_node(node_id):
        raise HTTPException(status_code=404, detail="Virtuele node niet gevonden")
