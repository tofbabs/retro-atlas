export type Impact = "low" | "medium" | "high";

export interface IncidentSummary {
  id: string;
  title: string;
  company: string;
  industry: string;
  category: string;
  impact: Impact;
  date: string;
  summary: string;
  source_url: string;
  source_label: string;
  simulator_id: string | null;
}

export interface IncidentDetail extends IncidentSummary {
  impact_details: string[];
  learnings: string[];
  quality_score: number | null;
}

export interface PaginatedIncidents {
  items: IncidentSummary[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ResolutionStep {
  order: number;
  action: string;
  rationale: string;
  outcome: string;
}

export interface SimulatorDetail {
  id: string;
  incident_id: string;
  title: string;
  opening_prompt: string;
  shortest_path: number;
  canonical_resolution: ResolutionStep[];
  distractors: string[];
}

export interface Facets {
  industries: string[];
  categories: string[];
  years: number[];
  impacts: Impact[];
}

export interface ChosenStep {
  action: string;
  is_distractor: boolean;
  matched_step_order: number | null;
}

export interface SimulatorRun {
  id: string;
  simulator_id: string;
  chosen_steps: ChosenStep[];
  overlap_required: number;
  total_steps: number;
  distractors_taken: number;
  started_at: string;
  completed_at: string | null;
}
