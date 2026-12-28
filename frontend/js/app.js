"use strict";

const form = document.getElementById("route-form");
const statusMessage = document.getElementById("status");
const mapStatus = document.getElementById("map-status");
const routeSummary = document.getElementById("route-summary");
const submitButton = form.querySelector("button");
let map;
let routeLayer;
let pending = false;

function clearRoute() {
  if (routeLayer) {
    map.removeLayer(routeLayer);
    routeLayer = null;
  }
  routeSummary.hidden = true;
  routeSummary.textContent = "";
}

function apiError(data, fallback) {
  if (typeof data?.error === "string" && data.error.trim()) return data.error;
  if (typeof data?.detail === "string") return data.detail;
  if (Array.isArray(data?.detail)) {
    return data.detail.map((item) => {
      const field = Array.isArray(item.loc) ? item.loc.filter((part) => part !== "body").join(".") : "Request";
      return `${field}: ${item.msg || "Invalid value"}`;
    }).join("; ") || fallback;
  }
  return fallback;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  if (pending) return;
  clearRoute();
  const inputs = [...form.querySelectorAll("input")];
  let firstInvalid = null;

  for (const input of inputs) {
    const valid = input.value.trim() !== "" &&
      Number.isFinite(input.valueAsNumber) && input.validity.valid;
    input.setAttribute("aria-invalid", String(!valid));
    if (!valid && !firstInvalid) firstInvalid = input;
  }

  if (firstInvalid) {
    statusMessage.textContent = "Enter all four coordinates within the latitude and longitude ranges shown above.";
    statusMessage.dataset.state = "error";
    firstInvalid.focus();
    return;
  }

  if (!map) {
    statusMessage.dataset.state = "error";
    statusMessage.textContent = "The map is unavailable. Reload the page before requesting a route.";
    return;
  }

  const coordinate = (id) => document.getElementById(id).valueAsNumber;
  const payload = {
    origin: { latitude: coordinate("origin-lat"), longitude: coordinate("origin-lon") },
    destination: { latitude: coordinate("destination-lat"), longitude: coordinate("destination-lon") },
    preference: "fastest",
  };
  pending = true;
  submitButton.disabled = true;
  submitButton.textContent = "Finding route…";
  form.setAttribute("aria-busy", "true");
  form.querySelectorAll("fieldset").forEach((fieldset) => { fieldset.disabled = true; });
  statusMessage.dataset.state = "info";
  statusMessage.textContent = "Requesting a driving route…";
  const controller = new AbortController();
  const timeout = setTimeout(() => controller.abort(), 20000);

  try {
    let response;
    try {
      response = await fetch("http://127.0.0.1:8000/trip/route", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "omit",
        body: JSON.stringify(payload),
        signal: controller.signal,
      });
    } catch (error) {
      if (error.name === "AbortError") throw error;
      throw new Error("Could not reach the API. Check that it is running and open the frontend on port 5500.");
    }
    let data;
    try {
      data = await response.json();
    } catch (error) {
      if (error.name === "AbortError") throw error;
      throw new Error(`The API returned an unreadable response (HTTP ${response.status}).`);
    }
    if (!response.ok || data?.status === "error") {
      throw new Error(apiError(data, `Route request failed (HTTP ${response.status}).`));
    }
    const geometry = data?.geometry;
    if (data?.status !== "ok" || geometry?.type !== "LineString" ||
        !Array.isArray(geometry.coordinates) || geometry.coordinates.length < 2 ||
        !geometry.coordinates.every((position) => Array.isArray(position) && position.length === 2 &&
          position.every(Number.isFinite) && Math.abs(position[0]) <= 180 && Math.abs(position[1]) <= 90) ||
        !Number.isFinite(data.distance_m) || data.distance_m < 0 ||
        !Number.isFinite(data.duration_s) || data.duration_s < 0) {
      throw new Error("The API returned invalid route data.");
    }
    routeLayer = L.geoJSON(geometry, { style: { color: "#1e40af", weight: 5 } }).addTo(map);
    map.fitBounds(routeLayer.getBounds(), { padding: [24, 24], maxZoom: 16 });
    routeSummary.textContent = `Distance: ${(data.distance_m / 1000).toLocaleString(undefined, { maximumFractionDigits: 2 })} km · Duration: ${(data.duration_s / 60).toLocaleString(undefined, { maximumFractionDigits: 1 })} min`;
    routeSummary.hidden = false;
    statusMessage.textContent = "Route received. Distance and duration are provider estimates.";
  } catch (error) {
    clearRoute();
    statusMessage.dataset.state = "error";
    statusMessage.textContent = error.name === "AbortError"
      ? "The route request timed out. Please try again."
      : error.message || "The route request failed. Please try again.";
  } finally {
    clearTimeout(timeout);
    pending = false;
    submitButton.disabled = false;
    submitButton.textContent = "Find Route";
    form.setAttribute("aria-busy", "false");
    form.querySelectorAll("fieldset").forEach((fieldset) => { fieldset.disabled = false; });
  }
});

function initializeMap() {
  if (!window.L) {
    mapStatus.textContent = "The map library could not load. Check your connection and reload the page.";
    return;
  }

  try {
    // Initial world view only; route endpoints come from the form.
    map = L.map("map").fitWorld();
    const tiles = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    });
    let tileError = false;
    tiles.on("tileerror", () => {
      tileError = true;
      mapStatus.textContent = "Some map tiles could not load. Check your connection and reload the page.";
    });
    tiles.on("loading", () => { tileError = false; });
    tiles.on("load", () => {
      if (!tileError) mapStatus.textContent = "Pan and zoom to explore the map.";
    });
    tiles.addTo(map);
  } catch {
    map = null;
    mapStatus.textContent = "The map could not initialize. Reload the page to try again.";
  }
}

initializeMap();
