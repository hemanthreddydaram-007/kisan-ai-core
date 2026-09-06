from pydantic import BaseModel, Field
from typing import List, Optional

class LocationDetails(BaseModel):
    latitude: float
    longitude: float
    region: Optional[str] = "Detected Location"

class WeatherMetrics(BaseModel):
    temperature_c: float = Field(description="Current air temperature at 2m in Celsius")
    relative_humidity_percent: int = Field(description="Relative humidity at 2m")
    precipitation_mm: float = Field(description="Precipitation/rainfall in mm")
    wind_speed_kmh: float = Field(description="Wind speed at 10m in km/h")

class CropWeatherAdvisory(BaseModel):
    crop: str = Field(description="Crop name in English and Telugu")
    risk_level: str = Field(description="'HIGH', 'MODERATE', or 'LOW'")
    predicted_threats: List[str] = Field(description="Pests or pathogens favored by this microclimate")
    advisory_en: str = Field(description="Actionable farming advisory in English")
    advisory_te: str = Field(description="Actionable farming advisory in Telugu")

class WeatherAdvisoryResponse(BaseModel):
    success: bool
    location: LocationDetails
    current_weather: WeatherMetrics
    advisories: List[CropWeatherAdvisory]