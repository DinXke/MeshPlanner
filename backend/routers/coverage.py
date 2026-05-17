from fastapi import APIRouter, HTTPException
from backend.models.coverage import CoverageResult, CombinedCoverageResult
from backend.services import analyzer_api
from backend.services.coverage_engine import compute_coverage, compute_combined_coverage
from backend.storage import virtual_nodes as store

router = APIRouter(prefix="/api/coverage", tags=["coverage"])


async def _get_node_any(node_id: str):
    """Zoek node in echte nodes en virtuele nodes."""
    node = await analyzer_api.get_node_by_id(node_id)
    if node:
        return node
    return store.get_virtual_node(node_id)


@router.get("/{node_id}", response_model=CoverageResult)
async def get_node_coverage(node_id: str):
    node = await _get_node_any(node_id)
    if not node:
        raise HTTPException(status_code=404, detail="Node niet gevonden")
    return await compute_coverage(node)


@router.get("/combined/all", response_model=CombinedCoverageResult)
async def get_combined_coverage():
    real_nodes = await analyzer_api.fetch_nodes()
    virtual = store.list_virtual_nodes()
    all_nodes = real_nodes + virtual
    if not all_nodes:
        raise HTTPException(status_code=404, detail="Geen nodes beschikbaar")
    return await compute_combined_coverage(all_nodes)
