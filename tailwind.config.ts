import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        paper: { DEFAULT: "#f5efe3", deep: "#ece3d1", card: "#fbf8f1" },
        ink: { DEFAULT: "#1f1a14", soft: "#5c5346", faint: "#8f8573" },
        clay: { DEFAULT: "#b4492b", soft: "#f0d9cf" },
        moss: { DEFAULT: "#3e5a43", soft: "#dbe5d6" },
        rule: "#d9ccb4",
      },
      fontFamily: {
        serif: ["Fraunces", "Georgia", "serif"],
        sans: ["Instrument Sans", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "monospace"],
      },
    },
  },
  plugins: [],
};

export default config;
