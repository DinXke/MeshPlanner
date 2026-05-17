from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import nodes, virtual_nodes, coverage

app = FastAPI(
    title="MeshPlanner API",
    description="Backend voor Meshtastic netwerk dekkingsplanning",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(nodes.router)
app.include_router(virtual_nodes.router)
app.include_router(coverage.router)


@app.get("/health")
def health():
    return {"status": "ok"}
