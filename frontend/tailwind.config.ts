import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#18212f",
        mist: "#f4f7fb",
        line: "#d9e2ec",
        signal: "#2f7d68",
        amber: "#b7791f"
      },
      boxShadow: {
        soft: "0 18px 60px rgba(24, 33, 47, 0.08)"
      }
    },
  },
  plugins: [require("@tailwindcss/typography")],
};

export default config;
