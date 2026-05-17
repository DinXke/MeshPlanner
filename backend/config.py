from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    analyzer_api_url: str = "https://analyzer.on8ar.eu"
    opentopodata_url: str = "https://api.opentopodata.org/v1/srtm30m"
    virtual_nodes_file: str = "/app/data/virtual_nodes.json"
    cache_ttl_seconds: int = 300
    coverage_radius_km: float = 15.0
    coverage_points: int = 360
    min_rx_power_dbm: float = -120.0

    class Config:
        env_file = ".env"


settings = Settings()
