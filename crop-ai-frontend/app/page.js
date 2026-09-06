import WeatherAdvisory from "@/components/WeatherAdvisory";

export default function Home() {
  return (
    <main
      style={{
        minHeight: "100vh",
        backgroundColor: "#f3f4f6",
        padding: "40px 16px",
        fontFamily: "system-ui, -apple-system, sans-serif",
      }}
    >
      <div style={{ maxWidth: "768px", margin: "0 auto" }}>
        <div style={{ marginBottom: "24px" }}>
          <h1 style={{ fontSize: "1.5rem", fontWeight: "800", color: "#166534", margin: 0 }}>
            🌱 AI Kisan Smart Farming Platform
          </h1>
          <p style={{ fontSize: "0.875rem", color: "#4b5563", margin: "4px 0 0 0" }}>
            Real-Time Agronomic Disease & Weather Intelligence
          </p>
        </div>

        <WeatherAdvisory />
      </div>
    </main>
  );
}