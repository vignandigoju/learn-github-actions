import { useEffect, useState } from "react";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export default function App() {
  const [health, setHealth] = useState("checking…");
  const [items, setItems] = useState([]);
  const [weather, setWeather] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const [healthRes, itemsRes, weatherRes] = await Promise.all([
          fetch(`${API_URL}/health`),
          fetch(`${API_URL}/items`),
          fetch(`${API_URL}/weather`),
        ]);
        setHealth((await healthRes.json()).status);
        setItems(await itemsRes.json());
        if (weatherRes.ok) setWeather(await weatherRes.json());
      } catch {
        setHealth("unreachable");
        setError(`Could not reach the API at ${API_URL}. Is the backend running?`);
      }
    }
    load();
  }, []);

  return (
    <main style={{ fontFamily: "system-ui, sans-serif", maxWidth: 560, margin: "40px auto", padding: "0 16px" }}>
      <h1>Learn GitHub Actions</h1>
      <p>
        Backend status: <strong>{health}</strong>
      </p>
      {error && <p style={{ color: "crimson" }}>{error}</p>}

      <h2>Learning checklist</h2>
      <ul>
        {items.map((item) => (
          <li key={item.id}>
            {item.done ? "✅" : "⬜"} {item.name}
          </li>
        ))}
      </ul>

      {weather && (
        <>
          <h2>Weather (from the public API, via FastAPI)</h2>
          <p>
            {weather.temperature_c} °C, wind {weather.wind_speed_kmh} km/h
          </p>
        </>
      )}
    </main>
  );
}
