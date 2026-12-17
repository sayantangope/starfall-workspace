import { useEffect, useState } from "react";
import { getHealth, type Health } from "./api/client";

// Pages to build: Network (React Flow graph), Scenario builder, Run timeline,
// Cause chains, Strategy comparison (P10/P50/P90).
export default function App() {
  const [health, setHealth] = useState<Health | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getHealth().then(setHealth).catch((e: Error) => setError(e.message));
  }, []);

  return (
    <main style={{ fontFamily: "system-ui", padding: 32, maxWidth: 720 }}>
      <h1>Starfall</h1>
      <p>See the cascade before it happens.</p>
      {health && <p>API {health.api} · engine {health.engine}</p>}
      {error && <p style={{ color: "crimson" }}>API unreachable: {error}</p>}
    </main>
  );
}
