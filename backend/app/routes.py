"""Request-time OSRM integration for the route-map prototype."""

import json
import socket
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen
from uuid import uuid4

from fastapi import APIRouter
from pydantic import ValidationError

from .schemas import RouteOption, TripRouteRequest, TripRouteResponse


router = APIRouter()
OSRM_ROUTE_URL = "https://router.project-osrm.org/route/v1/driving"
OSRM_TIMEOUT_SECONDS = 10


def routing_error(message: str) -> TripRouteResponse:
    return TripRouteResponse(status="error", provider="OSRM", error=message)


@router.post("/trip/route", response_model=TripRouteResponse, tags=["trip"])
def find_route(request: TripRouteRequest) -> TripRouteResponse:
    """Request the fastest driving route and any available alternatives."""
    coordinates = (
        f"{request.origin.longitude},{request.origin.latitude};"
        f"{request.destination.longitude},{request.destination.latitude}"
    )
    query = urlencode({
        "geometries": "geojson",
        "overview": "full",
        "alternatives": "true",
        "steps": "false",
    })
    upstream_request = Request(
        f"{OSRM_ROUTE_URL}/{coordinates}?{query}",
        headers={"Accept": "application/json", "User-Agent": "SafeRoute-BD-prototype"},
    )

    # This synchronous endpoint runs in FastAPI's worker thread pool.
    # No connection is opened at import time or during application startup.
    try:
        with urlopen(upstream_request, timeout=OSRM_TIMEOUT_SECONDS) as response:
            payload = json.load(response)
    except (TimeoutError, socket.timeout):
        return routing_error("OSRM timed out. Please try again later.")
    except HTTPError as exc:
        # OSRM can report unsnappable endpoints with an HTTP error status.
        try:
            with exc:
                failure = json.load(exc)
            if isinstance(failure, dict) and failure.get("code") in (
                "NoRoute", "NoSegment"
            ):
                return routing_error("No driving route was found for these endpoints.")
        except (ValueError, UnicodeError, OSError, HTTPException):
            pass
        return routing_error("OSRM is unavailable. Please try again later.")
    except URLError as exc:
        if isinstance(exc.reason, (TimeoutError, socket.timeout)):
            return routing_error("OSRM timed out. Please try again later.")
        return routing_error("OSRM is unavailable. Please try again later.")
    except (OSError, HTTPException):
        return routing_error("OSRM is unavailable. Please try again later.")
    except (ValueError, UnicodeError):
        return routing_error("OSRM returned a malformed response.")

    if not isinstance(payload, dict):
        return routing_error("OSRM returned a malformed response.")
    if not isinstance(payload.get("code"), str):
        return routing_error("OSRM returned a malformed response.")
    if payload["code"] in ("NoRoute", "NoSegment"):
        return routing_error("No driving route was found for these endpoints.")
    if payload.get("code") != "Ok":
        return routing_error("OSRM could not complete the route request.")

    routes = payload.get("routes")
    if not isinstance(routes, list):
        return routing_error("OSRM returned a malformed response.")
    if not routes:
        return routing_error("No driving route was found for these endpoints.")

    try:
        options = []
        for route in routes:
            # Require explicit GeoJSON type rather than relying on model defaults.
            if route["geometry"]["type"] != "LineString":
                raise ValueError("Expected a GeoJSON LineString.")
            options.append(RouteOption(
                route_id=str(uuid4()),
                geometry=route["geometry"],
                distance_m=route["distance"],
                duration_s=route["duration"],
                provider="OSRM",
            ))
    except (KeyError, TypeError, ValueError, ValidationError):
        return routing_error("OSRM returned a malformed response.")

    return TripRouteResponse(
        status="ok", **options[0].model_dump(), alternatives=options[1:]
    )
