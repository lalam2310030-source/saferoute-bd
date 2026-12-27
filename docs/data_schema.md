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
| `selection_status` | Whether the route is the planned/accepted route or an available alternative for the family. |
| `notes` | Brief relevant context about the route record. Do not use this field to infer safety or driver intent. |

### Route-family grouping

A route family groups a planned route with its related available alternatives for the same route context. Every route record in that family uses the same `route_family_id`. Keep all members of a family in the same evaluation split; the project uses held-out route families to reduce train/test leakage. Use a different family ID for a distinct route context. The scope does not define a route-ID format or more detailed family-boundary rules, so those should be documented when actual routes are selected.
