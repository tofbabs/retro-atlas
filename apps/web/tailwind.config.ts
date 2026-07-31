import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
    "./lib/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        bg: "#f2f0e8",
        "bg-alt": "#f8f7f3",
        panel: "#fffcf2",
        ink: "#10222e",
        muted: "#53626d",
        line: "#d8d4c7",
        accent: "#0f6e5f",
        high: "#b93c2b",
        medium: "#c7831f",
        low: "#2e8b57",
      },
      fontFamily: {
        sans: ["'Space Grotesk'", "system-ui", "sans-serif"],
        mono: ["'IBM Plex Mono'", "ui-monospace", "monospace"],
      },
      boxShadow: {
        panel: "0 14px 30px rgba(16, 34, 46, 0.08)",
      },
    },
  },
  plugins: [],
};

export default config;
