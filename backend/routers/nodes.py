from fastapi import APIRouter, HTTPException
from typing import List
from backend.models.node import Node
from backend.services import analyzer_api

router = APIRouter(prefix="/api/nodes", tags=["nodes"])


@router.get("", response_model=List[Node])
async def get_nodes():
    return await analyzer_api.fetch_nodes()


@router.get("/{node_id}", response_model=Node)
async def get_node(node_id: str):
    node = await analyzer_api.get_node_by_id(node_id)
    if not node:
        raise HTTPException(status_code=404, detail="Node niet gevonden")
    return node
