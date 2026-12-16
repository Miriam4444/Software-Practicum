from datetime import datetime, timezone
from typing import Annotated, Literal, Optional, Union
from beanie import Document
from pydantic import BaseModel, Field
from pymongo import DESCENDING, IndexModel
from enum import Enum

class Waterbody(str, Enum):
    FLETCHER_LAKE = "Fletcher Lake"
    DEAL_LAKE = "Deal Lake"
    JACKSON_WOODS = "Jackson Woods"
    LAKE_COMO = "Lake Como"
    LAKE_TAKANASSEE_WHALE_POND_BROOK = "Lake Takanassee / Whale Pond Brook"
    SHADOW_LAKE = "Shadow Lake"
    SILVER_LAKE = "Silver Lake"
    SPRING_LAKE = "Spring Lake"
    SUNSET_LAKE = "Sunset Lake"
    SYLVAN_LAKE = "Sylvan Lake"
    WESLEY_LAKE = "Wesley Lake"
    WRECK_POND = "Wreck Pond"

class WeatherConditions(str, Enum):
    STORM = "Storm (heavy rain)"
    RAIN = "Rain (steady rain)"
    SHOWERS = "Showers (intermittent rain)"
    OVERCAST = "Overcast"
    CLEAR = "CLEAR/SUNNY"

NonNegative = Annotated[float, Field(ge=0)]
OptionalReading = Union[NonNegative, Literal["N/A"]]

# Fields the client sends. Shared by the request schema and the stored document.
class WaterdataBase(BaseModel):
    source: Waterbody
    station: str = Field(min_length=1, max_length=100)
    conductivity: NonNegative
    waterTemperature: float
    dissolvedOxygen: NonNegative
    saturationDO: NonNegative
    ph: float = Field(ge=0, le=14)
    nitrate: OptionalReading = "N/A"
    ammonium: OptionalReading = "N/A"
    phosphate: OptionalReading = "N/A"
    turbidity: NonNegative
    pcFluoroSense: OptionalReading = "N/A"
    # Optional so the server can fill weather in from the phone's GPS and time
    # (service/weather.py). Older app builds still send them.
    pastWeather: Optional[WeatherConditions] = None
    currWeather: Optional[WeatherConditions] = None
    notes: Optional[str] = Field(default=None, max_length=2000)
    # when and where the sample was taken, from the phone; `created` is upload time
    sampledAt: Optional[datetime] = None
    latitude: Optional[float] = Field(default=None, ge=-90, le=90)
    longitude: Optional[float] = Field(default=None, ge=-180, le=180)
    # the station's id as it arrives over Bluetooth (1, 2, ...)
    deviceId: Optional[str] = Field(default=None, max_length=100)
    airTempF: Optional[float] = None
    rain24hIn: Optional[NonNegative] = None

class WaterdataCreate(WaterdataBase):
    fieldMembers: str = Field(default="", max_length=200)

class Waterdata(WaterdataBase, Document):
    fieldMembers: str = Field(min_length=1, max_length=300)
    created: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    # sha256 of the submitted reading, so a phone retrying the same upload
    # doesn't store it twice. Older records have none, hence the partial index.
    fingerprint: Optional[str] = None

    class Settings:
            name = "Waterdata"
            indexes = [
                IndexModel(
                    "fingerprint",
                    unique=True,
                    partialFilterExpression={"fingerprint": {"$type": "string"}},
                ),
                IndexModel([("created", DESCENDING), ("_id", DESCENDING)]),
            ]
