from pydantic import BaseModel
from typing import List, Optional


class CoveragePoint(BaseModel):
    lat: float
    lon: float
    rx_power_dbm: float
    distance_m: float
    elevation_m: float


class CoverageResult(BaseModel):
    node_id: str
    node_name: str
    center_lat: float
    center_lon: float
    points: List[CoveragePoint]
    geojson: dict


class CombinedCoverageResult(BaseModel):
    nodes: List[str]
    geojson: dict
