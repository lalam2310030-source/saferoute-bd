"""Pydantic v2 contracts for POST /trip/route; no routing is performed here."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


Latitude = Annotated[float, Field(ge=-90, le=90, allow_inf_nan=False)]
Longitude = Annotated[float, Field(ge=-180, le=180, allow_inf_nan=False)]
NonNegative = Annotated[float, Field(ge=0, allow_inf_nan=False)]
NonBlank = Annotated[str, Field(min_length=1, pattern=r"\S")]


class SchemaModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Coordinates(SchemaModel):
    """An endpoint in decimal degrees (WGS84)."""

    latitude: Latitude
    longitude: Longitude


class TripRouteRequest(SchemaModel):
    origin: Coordinates
    destination: Coordinates
    preference: Literal["fastest"] = Field(
        default="fastest",
        description="Only fastest routing is supported by the MVP; does not express route safety.",
    )


class RouteGeometry(SchemaModel):
    """GeoJSON LineString with at least two [longitude, latitude] positions."""

    type: Literal["LineString"] = "LineString"
    coordinates: Annotated[list[tuple[Longitude, Latitude]], Field(min_length=2)]


class RouteOption(SchemaModel):
    """A route returned by a provider, also used for each alternative."""

    route_id: NonBlank
    geometry: RouteGeometry
    distance_m: NonNegative
    duration_s: NonNegative
    provider: NonBlank = Field(description="Name of the actual routing provider.")


class TripRouteResponse(SchemaModel):
    status: Literal["ok", "error"]
    route_id: NonBlank | None = None
    geometry: RouteGeometry | None = None
    distance_m: NonNegative | None = None
    duration_s: NonNegative | None = None
    provider: NonBlank | None = Field(
        default=None, description="Actual or attempted provider, if known."
    )
    alternatives: list[RouteOption] = Field(default_factory=list)
    error: NonBlank | None = Field(
        default=None, description="Readable failure message; null on success."
    )

    @model_validator(mode="after")
    def validate_outcome(self) -> "TripRouteResponse":
        route_fields = (self.route_id, self.geometry, self.distance_m, self.duration_s)
        if self.status == "ok":
            if any(value is None for value in (*route_fields, self.provider)):
                raise ValueError("Successful routing requires all primary route fields.")
            if self.error is not None:
                raise ValueError("Successful routing must not include an error.")
        else:
            if self.error is None:
                raise ValueError("Failed routing requires a readable error.")
            if any(value is not None for value in route_fields) or self.alternatives:
                raise ValueError("Failed routing must not include route data.")
        return self
