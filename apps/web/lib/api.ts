import type {
  ChosenStep,
  Facets,
  IncidentDetail,
  PaginatedIncidents,
  SimulatorDetail,
  SimulatorRun,
} from "./types";

// Server components run inside the web container where "localhost" is not the
// API; API_BASE_URL (e.g. http://api:8000 under Compose) takes priority there.
const BASE =
  (typeof window === "undefined" && process.env.API_BASE_URL) ||
  process.env.NEXT_PUBLIC_API_BASE_URL ||
  "http://localhost:8000";

async function get<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    ...init,
    headers: { accept: "application/json", ...(init?.headers || {}) },
    cache: "no-store",
  });
  if (!res.ok) {
    throw new Error(`API ${path} → ${res.status}`);
  }
  return (await res.json()) as T;
}

export interface ListParams {
  q?: string;
  industry?: string;
  category?: string;
  impact?: string;
  year?: number;
  sort?: "date_desc" | "date_asc" | "impact_desc";
  page?: number;
  page_size?: number;
}

export const api = {
  listIncidents: (params: ListParams = {}) => {
    const qs = new URLSearchParams();
    for (const [k, v] of Object.entries(params)) {
      if (v !== undefined && v !== null && v !== "" && v !== "all") {
        qs.set(k, String(v));
      }
    }
    const query = qs.toString();
    return get<PaginatedIncidents>(`/incidents${query ? `?${query}` : ""}`);
  },
  facets: () => get<Facets>("/incidents/facets"),
  incident: (id: string) => get<IncidentDetail>(`/incidents/${id}`),
  simulator: (id: string) => get<SimulatorDetail>(`/simulators/${id}`),
  createRun: async (
    simulatorId: string,
    chosen: ChosenStep[],
    accessToken?: string | null
  ): Promise<SimulatorRun> => {
    const headers: Record<string, string> = { "content-type": "application/json" };
    // When signed in, forward the Supabase JWT so the API attributes the run to
    // the user; the API ignores any client-supplied user_ref in that case.
    if (accessToken) headers.authorization = `Bearer ${accessToken}`;
    const res = await fetch(`${BASE}/simulators/${simulatorId}/runs`, {
      method: "POST",
      headers,
      body: JSON.stringify({ chosen_steps: chosen }),
    });
    if (!res.ok) throw new Error(`API createRun → ${res.status}`);
    return (await res.json()) as SimulatorRun;
  },
};
