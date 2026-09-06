"use client";

import React, { useState } from "react";

interface WeatherMetrics {
  temperature_c: number;
  relative_humidity_percent: number;
  precipitation_mm: number;
  wind_speed_kmh: number;
}

interface CropAdvisory {
  crop: string;
  risk_level: string;
  predicted_threats: string[];
  advisory_en: string;
  advisory_te: string;
}

interface WeatherResponse {
  success: boolean;
  location: {
    latitude: number;
    longitude: number;
    region?: string;
  };
  current_weather: WeatherMetrics;
  advisories: CropAdvisory[];
}

export default function WeatherAdvisory() {
  const [data, setData] = useState<WeatherResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [locationSource, setLocationSource] = useState<string>("");

  // Manual input state
  const [latInput, setLatInput] = useState<string>("");
  const [lonInput, setLonInput] = useState<string>("");

  const fetchAdvisoryData = async (
    lat?: number | null,
    lon?: number | null,
    source: string = "IP Fallback"
  ) => {
    setLoading(true);
    setError(null);
    try {
      const query =
        lat != null && lon != null
          ? `?lat=${lat}&lon=${lon}`
          : "";
      const res = await fetch(`http://127.0.0.1:8000/weather-advisory${query}`);
      if (!res.ok) throw new Error("Failed to connect to backend server.");
      const result: WeatherResponse = await res.json();
      setData(result);
      setLocationSource(source);
    } catch (err: unknown) {
      if (err instanceof Error) {
        setError(err.message);
      } else {
        setError("An unexpected error occurred.");
      }
    } finally {
      setLoading(false);
    }
  };

  const handleUseCurrentLocation = (e: React.MouseEvent) => {
    e.preventDefault();
    if (typeof window !== "undefined" && "geolocation" in navigator) {
      setLoading(true);
      navigator.geolocation.getCurrentPosition(
        (pos) => {
          fetchAdvisoryData(pos.coords.latitude, pos.coords.longitude, "Device GPS (Precise)");
        },
        (err) => {
          console.warn("GPS unavailable, fallback to IP:", err.message);
          fetchAdvisoryData(null, null, "IP Auto-Detect (ISP Location)");
        },
        {
          enableHighAccuracy: true,
          timeout: 8000,
          maximumAge: 0,
        }
      );
    } else {
      fetchAdvisoryData(null, null, "IP Auto-Detect (ISP Location)");
    }
  };

  const handleManualLocationSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const lat = parseFloat(latInput);
    const lon = parseFloat(lonInput);

    if (isNaN(lat) || isNaN(lon)) {
      setError("Please enter valid numerical Latitude and Longitude values.");
      return;
    }
    fetchAdvisoryData(lat, lon, `Manual Entry (${lat.toFixed(2)}, ${lon.toFixed(2)})`);
  };

  return (
    <div
      style={{
        background: "#ffffff",
        padding: "24px",
        borderRadius: "12px",
        border: "1px solid #e5e7eb",
        boxShadow: "0 1px 3px rgba(0,0,0,0.1)",
        fontFamily: "system-ui, -apple-system, sans-serif",
      }}
    >
      <div style={{ marginBottom: "20px" }}>
        <h2 style={{ fontSize: "1.25rem", fontWeight: "700", color: "#111827", margin: 0 }}>
          🌾 Real-Time Crop Disease & Weather Advisory
        </h2>
        <p style={{ fontSize: "0.85rem", color: "#6b7280", margin: "4px 0 0 0" }}>
          Choose how you want to provide your location to check local microclimate risks.
        </p>
      </div>

      {/* Location Selector Card */}
      <div
        style={{
          background: "#f9fafb",
          border: "1px solid #e5e7eb",
          borderRadius: "8px",
          padding: "16px",
          marginBottom: "20px",
        }}
      >
        <div style={{ display: "flex", flexDirection: "column", gap: "16px" }}>
          {/* Option A: Use Current Location */}
          <div>
            <span style={{ fontSize: "0.85rem", fontWeight: "600", color: "#374151", display: "block", marginBottom: "8px" }}>
              Option 1: Auto-Detect
            </span>
            <button
              type="button"
              onClick={handleUseCurrentLocation}
              disabled={loading}
              style={{
                width: "100%",
                padding: "10px 16px",
                backgroundColor: "#16a34a",
                color: "#ffffff",
                fontSize: "0.875rem",
                fontWeight: "600",
                borderRadius: "6px",
                border: "none",
                cursor: loading ? "not-allowed" : "pointer",
                opacity: loading ? 0.7 : 1,
              }}
            >
              📍 Use Current Device Location
            </button>
          </div>

          <div style={{ display: "flex", alignItems: "center", textAlign: "center" }}>
            <div style={{ flex: 1, borderBottom: "1px solid #e5e7eb" }}></div>
            <span style={{ padding: "0 8px", fontSize: "0.75rem", color: "#9ca3af", textTransform: "uppercase" }}>
              OR
            </span>
            <div style={{ flex: 1, borderBottom: "1px solid #e5e7eb" }}></div>
          </div>

          {/* Option B: Manual Coordinates */}
          <form onSubmit={handleManualLocationSubmit}>
            <span style={{ fontSize: "0.85rem", fontWeight: "600", color: "#374151", display: "block", marginBottom: "8px" }}>
              Option 2: Enter Coordinates Manually
            </span>
            <div style={{ display: "flex", gap: "8px", flexWrap: "wrap", marginBottom: "10px" }}>
              <input
                type="number"
                step="any"
                placeholder="Latitude (e.g. 13.6288)"
                value={latInput}
                onChange={(e) => setLatInput(e.target.value)}
                style={{
                  flex: 1,
                  minWidth: "140px",
                  padding: "8px 12px",
                  fontSize: "0.85rem",
                  borderRadius: "6px",
                  border: "1px solid #d1d5db",
                  outline: "none",
                }}
              />
              <input
                type="number"
                step="any"
                placeholder="Longitude (e.g. 79.4192)"
                value={lonInput}
                onChange={(e) => setLonInput(e.target.value)}
                style={{
                  flex: 1,
                  minWidth: "140px",
                  padding: "8px 12px",
                  fontSize: "0.85rem",
                  borderRadius: "6px",
                  border: "1px solid #d1d5db",
                  outline: "none",
                }}
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              style={{
                width: "100%",
                padding: "8px 16px",
                backgroundColor: "#2563eb",
                color: "#ffffff",
                fontSize: "0.875rem",
                fontWeight: "600",
                borderRadius: "6px",
                border: "none",
                cursor: loading ? "not-allowed" : "pointer",
              }}
            >
              🔍 Fetch Advisory for Coordinates
            </button>
          </form>
        </div>
      </div>

      {/* Loading state */}
      {loading && (
        <div style={{ padding: "16px", background: "#f9fafb", borderRadius: "8px", textAlign: "center" }}>
          <p style={{ margin: 0, color: "#4b5563", fontSize: "0.875rem" }}>
            📡 Fetching real-time microclimate data & disease risk...
          </p>
        </div>
      )}

      {/* Error state */}
      {error && !loading && (
        <div style={{ padding: "16px", background: "#fef2f2", borderRadius: "8px", color: "#b91c1c", marginBottom: "16px" }}>
          <p style={{ margin: 0, fontSize: "0.875rem" }}>⚠️ {error}</p>
        </div>
      )}

      {/* Data display */}
      {!loading && data && (
        <div>
          <div style={{ marginBottom: "16px", borderBottom: "1px solid #f3f4f6", paddingBottom: "12px" }}>
            <p style={{ fontSize: "0.8rem", color: "#6b7280", margin: 0 }}>
              Source: <strong style={{ color: "#374151" }}>{locationSource}</strong> | Location:{" "}
              <strong>{data.location?.latitude?.toFixed(4)}, {data.location?.longitude?.toFixed(4)}</strong>
            </p>
          </div>

          {/* Metric Cards Grid */}
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(130px, 1fr))",
              gap: "12px",
              marginBottom: "20px",
            }}
          >
            <div style={{ padding: "12px", background: "#eff6ff", borderRadius: "8px", textAlign: "center" }}>
              <span style={{ fontSize: "0.75rem", color: "#2563eb", display: "block" }}>Temperature</span>
              <span style={{ fontSize: "1.25rem", fontWeight: "700", color: "#1e3a8a" }}>
                {data.current_weather.temperature_c}°C
              </span>
            </div>
            <div style={{ padding: "12px", background: "#ecfeff", borderRadius: "8px", textAlign: "center" }}>
              <span style={{ fontSize: "0.75rem", color: "#0891b2", display: "block" }}>Humidity</span>
              <span style={{ fontSize: "1.25rem", fontWeight: "700", color: "#164e63" }}>
                {data.current_weather.relative_humidity_percent}%
              </span>
            </div>
            <div style={{ padding: "12px", background: "#eef2ff", borderRadius: "8px", textAlign: "center" }}>
              <span style={{ fontSize: "0.75rem", color: "#4f46e5", display: "block" }}>Precipitation</span>
              <span style={{ fontSize: "1.25rem", fontWeight: "700", color: "#312e81" }}>
                {data.current_weather.precipitation_mm} mm
              </span>
            </div>
            <div style={{ padding: "12px", background: "#f0fdfa", borderRadius: "8px", textAlign: "center" }}>
              <span style={{ fontSize: "0.75rem", color: "#0d9488", display: "block" }}>Wind Speed</span>
              <span style={{ fontSize: "1.25rem", fontWeight: "700", color: "#134e4a" }}>
                {data.current_weather.wind_speed_kmh} km/h
              </span>
            </div>
          </div>

          {/* Advisories list */}
          <div style={{ display: "flex", flexDirection: "column", gap: "12px" }}>
            {data.advisories.map((adv, idx) => {
              const isHigh = adv.risk_level === "HIGH";
              const isMod = adv.risk_level === "MODERATE";
              const borderColor = isHigh ? "#ef4444" : isMod ? "#f59e0b" : "#22c55e";
              const badgeBg = isHigh ? "#dc2626" : isMod ? "#d97706" : "#16a34a";

              return (
                <div
                  key={idx}
                  style={{
                    padding: "16px",
                    borderRadius: "8px",
                    background: "#f9fafb",
                    borderLeft: `5px solid ${borderColor}`,
                  }}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                    <h3 style={{ margin: 0, fontSize: "1rem", fontWeight: "700", color: "#111827" }}>
                      {adv.crop}
                    </h3>
                    <span
                      style={{
                        fontSize: "0.75rem",
                        fontWeight: "700",
                        color: "#ffffff",
                        padding: "2px 8px",
                        borderRadius: "12px",
                        backgroundColor: badgeBg,
                      }}
                    >
                      {adv.risk_level} RISK
                    </span>
                  </div>
                  <p style={{ margin: "8px 0 4px 0", fontSize: "0.8rem", fontWeight: "600", color: "#4b5563" }}>
                    Threats: {adv.predicted_threats.join(", ")}
                  </p>
                  <p style={{ margin: "4px 0", fontSize: "0.875rem", color: "#1f2937" }}>
                    <strong>Advisory:</strong> {adv.advisory_en}
                  </p>
                  <p style={{ margin: "4px 0 0 0", fontSize: "0.875rem", color: "#374151" }}>
                    <strong>సూచన:</strong> {adv.advisory_te}
                  </p>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}