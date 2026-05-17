import math
from typing import List, Tuple
from backend.models.node import Node
from backend.models.coverage import CoverageResult, CoveragePoint, CombinedCoverageResult
from backend.services.terrain import get_elevations
from backend.config import settings


def fspl_db(distance_m: float, frequency_mhz: float) -> float:
    """Free-Space Path Loss: FSPL(dB) = 20*log10(d) + 20*log10(f_hz) - 147.55"""
    if distance_m <= 0:
        return 0.0
    f_hz = frequency_mhz * 1e6
    return 20 * math.log10(distance_m) + 20 * math.log10(f_hz) - 147.55


def rx_power_dbm(node: Node, distance_m: float, rx_gain_dbi: float = 2.15) -> float:
    """P_rx(dBm) = P_tx(dBm) + G_tx(dBi) + G_rx(dBi) - FSPL(dB)"""
    loss = fspl_db(distance_m, node.frequency_mhz)
    return node.tx_power_dbm + node.antenna_gain_dbi + rx_gain_dbi - loss


def destination_point(
    lat: float, lon: float, bearing_deg: float, distance_m: float
) -> Tuple[float, float]:
    """Bereken doelpunt gegeven startpunt, richting en afstand."""
    R = 6371000.0
    d = distance_m / R
    b = math.radians(bearing_deg)
    lat1 = math.radians(lat)
    lon1 = math.radians(lon)

    lat2 = math.asin(
        math.sin(lat1) * math.cos(d) + math.cos(lat1) * math.sin(d) * math.cos(b)
    )
    lon2 = lon1 + math.atan2(
        math.sin(b) * math.sin(d) * math.cos(lat1),
        math.cos(d) - math.sin(lat1) * math.sin(lat2),
    )
    return math.degrees(lat2), math.degrees(lon2)


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371000.0
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(dlon / 2) ** 2
    )
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


async def compute_coverage(node: Node) -> CoverageResult:
    """Bereken dekkingscirkel voor een node (360 richtingen × variabele afstanden)."""
    n_points = settings.coverage_points
    radius_m = settings.coverage_radius_km * 1000
    step_m = radius_m / 10

    # Genereer punten op max-afstand per richting
    bearings = [i * (360 / n_points) for i in range(n_points)]
    edge_locations = [
        destination_point(node.lat, node.lon, b, radius_m) for b in bearings
    ]

    elevations = await get_elevations(edge_locations)
    node_elevation = await _get_node_elevation(node)

    points: List[CoveragePoint] = []
    polygon_coords = []

    for (dest_lat, dest_lon), elev in zip(edge_locations, elevations):
        dist = haversine_m(node.lat, node.lon, dest_lat, dest_lon)
        power = rx_power_dbm(node, dist)
        points.append(
            CoveragePoint(
                lat=dest_lat,
                lon=dest_lon,
                rx_power_dbm=power,
                distance_m=dist,
                elevation_m=elev,
            )
        )
        polygon_coords.append([dest_lon, dest_lat])

    # Sluit polygoon
    if polygon_coords:
        polygon_coords.append(polygon_coords[0])

    geojson = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "node_id": node.id,
                    "node_name": node.name,
                    "frequency_mhz": node.frequency_mhz,
                    "tx_power_dbm": node.tx_power_dbm,
                },
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [polygon_coords],
                },
            }
        ],
    }

    return CoverageResult(
        node_id=node.id,
        node_name=node.name,
        center_lat=node.lat,
        center_lon=node.lon,
        points=points,
        geojson=geojson,
    )


async def compute_combined_coverage(nodes: List[Node]) -> CombinedCoverageResult:
    features = []
    node_ids = []

    for node in nodes:
        result = await compute_coverage(node)
        node_ids.append(node.id)
        features.extend(result.geojson["features"])

    return CombinedCoverageResult(
        nodes=node_ids,
        geojson={"type": "FeatureCollection", "features": features},
    )


async def _get_node_elevation(node: Node) -> float:
    if node.altitude_m > 0:
        return node.altitude_m
    from backend.services.terrain import get_elevation
    return await get_elevation(node.lat, node.lon)
