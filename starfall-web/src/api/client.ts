// Replace with the client generated from starfall-api's openapi.json (npm run gen:api).
const BASE = import.meta.env.VITE_API_URL ?? "/api";

export type Health = { status: string; api: string; engine: string };

export async function getHealth(): Promise<Health> {
  const r = await fetch(`${BASE}/health`);
  if (!r.ok) throw new Error(`API ${r.status}`);
  return r.json();
}
