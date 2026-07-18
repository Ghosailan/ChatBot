import type { Config } from "tailwindcss";

/**
 * Design tokens extracted from the ZERO website screenshot:
 * - Near-black charcoal header (not pure black)
 * - Seafoam/mint accent (icon badges, pill highlights)
 * - Deep navy-slate for headings
 * - Muted gray body text
 * These are namespaced under `zero.*` so they never collide with
 * whatever theme the host page (ZERO's own site) already uses.
 */
const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        zero: {
          dark: "#17181C",
          darkAlt: "#1E2025",
          navy: "#1E2A45",
          mint: "#6EE7D2",
          mintDark: "#45C4A8",
          mintLight: "#E9FBF6",
          gray: "#6B7280",
          grayLight: "#F3F4F6",
        },
      },
      borderRadius: {
        "4xl": "2rem",
      },
      fontFamily: {
        sans: ["var(--font-cairo)", "system-ui", "sans-serif"],
      },
      boxShadow: {
        widget: "0 12px 40px -8px rgba(23, 24, 28, 0.35)",
        bubble: "0 2px 8px -2px rgba(23, 24, 28, 0.15)",
      },
      keyframes: {
        "bounce-dot": {
          "0%, 80%, 100%": { transform: "scale(0.6)", opacity: "0.4" },
          "40%": { transform: "scale(1)", opacity: "1" },
        },
      },
      animation: {
        "bounce-dot": "bounce-dot 1.4s infinite ease-in-out both",
      },
    },
  },
  plugins: [],
};

export default config;
