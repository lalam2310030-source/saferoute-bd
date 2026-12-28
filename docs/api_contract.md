# API contract

## POST /trip/route

The request schema is `TripRouteRequest` in `backend/app/schemas.py`.
`origin` and `destination` each contain `latitude` and `longitude` in decimal
WGS84 degrees. Latitude must be between -90 and 90; longitude must be between
-180 and 180.

### Route preference

`preference` accepts only `"fastest"` and defaults to `"fastest"` when omitted.
The MVP is designed to use OSRM's standard Route service, which provides
fastest-route behavior under the configured routing profile. It does not
provide a shortest-distance objective. `"shortest"` and all other preference
values are rejected by request validation. Available alternatives must not
be described as shortest routes. Route preference does not express safety.

These models define the contract only; they do not call OSRM or implement
the endpoint.
