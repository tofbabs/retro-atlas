import type { Impact } from "./types";

export const impactColor: Record<Impact, string> = {
  low: "bg-low",
  medium: "bg-medium",
  high: "bg-high",
};

export const impactLabel: Record<Impact, string> = {
  low: "Low",
  medium: "Medium",
  high: "High",
};
