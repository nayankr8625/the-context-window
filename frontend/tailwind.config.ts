import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  darkMode: "class",
  theme: {
    extend: {
      colors: {
        ink: "#07070c",
        paper: "#101018",
        line: "#25253a",
        fog: "#8b89a0",
        ivory: "#f4f1ea",
        amber: {
          400: "#f5c451",
          500: "#f0b429",
        },
        mint: {
          400: "#6eecd0",
          500: "#3ee0b2",
        },
        violet: {
          400: "#a78bfa",
          500: "#8b7cff",
          600: "#7c6ef2",
          700: "#6d5ce0",
        },
      },
      boxShadow: {
        glow: "0 0 40px rgba(139, 124, 255, 0.18)",
      },
    },
  },
  plugins: [],
};

export default config;
