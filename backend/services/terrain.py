import httpx
from typing import List, Tuple
from backend.config import settings

_terrain_cache: dict = {}


async def get_elevations(locations: List[Tuple[float, float]]) -> List[float]:
    """Haal elevaties op via OpenTopoData (max 100 per request)."""
    result = []
    uncached = []
    uncached_idx = []

    for i, (lat, lon) in enumerate(locations):
        key = (round(lat, 5), round(lon, 5))
        if key in _terrain_cache:
            result.append(_terrain_cache[key])
        else:
            result.append(None)
            uncached.append((lat, lon, i))
            uncached_idx.append(i)

    # Batch requests van max 100
    batch_size = 100
    for batch_start in range(0, len(uncached), batch_size):
        batch = uncached[batch_start : batch_start + batch_size]
        locs_str = "|".join(f"{lat},{lon}" for lat, lon, _ in batch)

        async with httpx.AsyncClient(timeout=15.0) as client:
            try:
                resp = await client.get(
                    settings.opentopodata_url,
                    params={"locations": locs_str},
                )
                resp.raise_for_status()
                data = resp.json()
                elevations = [r.get("elevation") or 0.0 for r in data.get("results", [])]
            except Exception:
                elevations = [0.0] * len(batch)

        for (lat, lon, orig_idx), elev in zip(batch, elevations):
            key = (round(lat, 5), round(lon, 5))
            _terrain_cache[key] = elev
            result[orig_idx] = elev

    return [e if e is not None else 0.0 for e in result]


async def get_elevation(lat: float, lon: float) -> float:
    elevs = await get_elevations([(lat, lon)])
    return elevs[0]
