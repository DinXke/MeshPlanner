from pydantic import BaseModel, Field
from typing import Optional


class Node(BaseModel):
    id: str
    name: str
    lat: float
    lon: float
    altitude_m: float = 0.0
    frequency_mhz: float = 868.0
    tx_power_dbm: float = 27.0
    antenna_gain_dbi: float = 2.15
    antenna_height_m: float = 10.0
    is_virtual: bool = False
    role: Optional[str] = None
    last_seen: Optional[str] = None
    relay_active: Optional[bool] = None


class VirtualNode(Node):
    is_virtual: bool = True


class VirtualNodeCreate(BaseModel):
    name: str
    lat: float
    lon: float
    altitude_m: float = 0.0
    frequency_mhz: float = 868.0
    tx_power_dbm: float = 27.0
    antenna_gain_dbi: float = 2.15
    antenna_height_m: float = 10.0


class VirtualNodeUpdate(BaseModel):
    name: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    altitude_m: Optional[float] = None
    frequency_mhz: Optional[float] = None
    tx_power_dbm: Optional[float] = None
    antenna_gain_dbi: Optional[float] = None
    antenna_height_m: Optional[float] = None
