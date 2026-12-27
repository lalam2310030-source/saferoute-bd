# Scenario Labeling Guide

This guide defines conservative labels for the SafeRoute BD prototype described in the project scope. Labels describe observed GPS movement relative to a planned or accepted route and destination. They do not describe a driver's intent or whether a location is safe.

## Trip-level labels and rules

| Scenario name | Trip-level label | Labeling rule | When to use unknown |
|---|---|---|---|
| Normal planned-route movement | `normal` | The usable trace generally follows the planned or accepted route toward the destination. Small GPS variation or brief, ordinary variation does not by itself change this label. | Use `unknown` if GPS quality or route coverage is too poor to tell whether the trace follows the route. |
| Legal detour toward the destination | `legal_detour` | The trace takes a plausible available road alternative or detour, remains consistent with road-network context, and continues toward the destination. | Use `unknown` if the route context, trace, or destination progress is insufficient to distinguish a legal detour from a departure. |
| Ordinary stop or slowdown | `ordinary_stop_slowdown` | The trace pauses or slows while remaining on or near the planned or accepted route, without evidence of persistent departure. | Use `unknown` if GPS gaps or noise prevent determining whether the vehicle stopped, slowed, or left the route. |
| Persistent departure from the planned or accepted route | `persistent_departure` | The trace shows a sustained departure from the planned or accepted route that cannot reasonably be explained as a legal detour or ordinary stop/slowdown. This is a movement-pattern label only. | Use `unknown` when persistence, route context, or GPS quality is ambiguous, or when the trace ends before the pattern can be assessed. |
| Movement away from the destination after a departure | `away_after_departure` | After a persistent departure, the usable trace shows movement away from the destination. Apply only when both the departure and direction of subsequent movement are supported by the trace. | Use `unknown` if the departure is uncertain, destination progress cannot be assessed, or the relevant trace is incomplete or unreliable. |
| Unknown or unusable GPS trace | `unknown` | The trace is missing, too sparse, too noisy, or otherwise unsuitable for a reliable scenario label. Do not force it into another category. | This is the label when the trace cannot be reliably interpreted. |

These categories describe the observed trip pattern. A trace that changes pattern over time may receive a trip-level label for its most relevant supported scenario, while preserving the time-local evidence in lower-level labels. Do not infer a more concerning category from a single noisy point or brief deviation.

## Point-level and window-level labels

Point-level or window-level labels describe local portions of a trace and support review of how the trip-level pattern developed. A point or window can be marked as planned-route movement, detour, stop/slowdown, departure, movement away after departure, or unknown where supported by the available data.

The trip-level label summarizes the usable trace; it is not automatically the label of every point or window. For example, a trip labeled `persistent_departure` can contain an earlier window labeled `normal`, followed by departure windows. A trip labeled `away_after_departure` should have evidence of departure first and subsequent windows that support movement away from the destination. Unclear portions remain `unknown`; they should not be filled in by assuming continuity.

## Short examples

- A trace follows the planned route, pauses briefly at a location, then resumes toward the destination: `ordinary_stop_slowdown` if the pause is the notable scenario and the route remains clear; otherwise `normal` with a local stop/slowdown window.
- A trace uses a plausible road alternative and continues toward the destination: `legal_detour`.
- A trace leaves the accepted route for a sustained period, with no supported legal-detour explanation: `persistent_departure`.
- After that departure, later usable windows show travel away from the destination: `away_after_departure`.
- GPS points are sparse or noisy enough that route adherence cannot be assessed: `unknown`.

## Thresholds and interpretation

Exact distance and duration thresholds must be selected using the validation data; they must not be invented in this guide.

Route deviation is not proof of danger, crime, or driver intent. These labels support research into movement patterns and a non-emergency review warning, as described in the project scope; they do not establish why a deviation occurred or guarantee that a route is safe.
