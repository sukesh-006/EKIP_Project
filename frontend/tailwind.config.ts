import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        ink: {
          950: "#0B1220",
          900: "#0F1729",
          800: "#161F35",
          700: "#232C45",
        },
        canvas: "#F7F8FA",
        accent: {
          DEFAULT: "#3454D1",
          soft: "#E8ECFB",
          strong: "#26399C",
        },
        success: { DEFAULT: "#1F9D6E", soft: "#E4F6EE" },
        warning: { DEFAULT: "#D68A1F", soft: "#FBF0DD" },
        danger: { DEFAULT: "#D14343", soft: "#FBE8E8" },
        slate: {
          50: "#F7F8FA",
          100: "#EEF0F4",
          400: "#8993A6",
          500: "#5B6472",
          700: "#333B4D",
          900: "#111827",
        },
      },
      fontFamily: {
        display: ["var(--font-display)", "sans-serif"],
        body: ["var(--font-body)", "sans-serif"],
        mono: ["var(--font-mono)", "monospace"],
      },
      borderRadius: {
        card: "10px",
      },
      boxShadow: {
        card: "0 1px 2px rgba(15, 23, 41, 0.06), 0 1px 0 rgba(15, 23, 41, 0.04)",
      },
    },
  },
  plugins: [],
};

export default config;
