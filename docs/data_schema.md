# Data Schema

## Route catalog

`data/samples/route_catalog.csv` records planned routes and available alternatives. The sample catalog currently contains only its header; add route rows only when route names, coordinates, and source details are available from documented project data.

| Column | Meaning |
|---|---|
| `route_family_id` | Stable identifier for a route family. Assign the same value to the planned route and its related alternatives so they remain grouped together in evaluation splits. |
| `area` | Study area for the route, such as Dhaka or Gazipur. |
| `origin_name` | Documented name of the route origin. |
| `destination_name` | Documented name of the route destination. |
| `origin_lat` | Latitude of the route origin. |
| `origin_lon` | Longitude of the route origin. |
| `destination_lat` | Latitude of the route destination. |
| `destination_lon` | Longitude of the route destination. |
| `route_source` | Source used to obtain or define the route, such as OSRM route geometry with OpenStreetMap road-network context. |
| `route_version` | Identifier or version for the route geometry or route record, when available. |
| `selection_status` | Route role only. Allowed values: `planned` (proposed planned route), `accepted` (route accepted for the family), or `available_alternative` (an available alternative in the family). |
| `verification_status` | Verification state. Allowed values: `pending` (verification is not complete), `verified` (both endpoint names and coordinates are confirmed against their exact OSM source pages and the route check is `routable`), or `unresolved` (verification was attempted but a required fact or route check could not be confirmed). |
| `origin_osm_url` | Direct URL of the exact OpenStreetMap node, way, or relation source page used to verify the origin name and coordinates. Leave empty until a source is identified; do not invent links. |
| `destination_osm_url` | Direct URL of the exact OpenStreetMap node, way, or relation source page used to verify the destination name and coordinates. Leave empty until a source is identified; do not invent links. |
| `route_check_status` | Route-source check result. Allowed values: `not_checked` (no check completed), `routable` (the documented route source returned a usable path for the pair), or `unavailable` (the check could not establish a usable path, including service failure or no route returned). Record the reason in `notes`. |
| `verified_at` | Date on which endpoint verification and the successful route check were completed, in `YYYY-MM-DD` format. Required when `verification_status` is `verified`; otherwise leave empty. |
| `notes` | Brief relevant context about the route record. Do not use this field to infer safety or driver intent. |

### Verification rules

Route role and verification state are independent. A `planned`, `accepted`, or `available_alternative` route may still have verification pending or unresolved. A `verified` record must include both exact OSM source URLs, a `routable` route check, and `verified_at`. Record source retrieval dates and route-check details in `notes`, including the reason for any unresolved verification or unavailable route. These fields describe source verification and routing availability; they do not label crime, danger, or safety.

### Route-family grouping

A route family groups a planned route with its related available alternatives for the same route context. Every route record in that family uses the same `route_family_id`. Keep all members of a family in the same evaluation split; the project uses held-out route families to reduce train/test leakage. Use a different family ID for a distinct route context. The scope does not define a route-ID format or more detailed family-boundary rules, so those should be documented when actual routes are selected.
