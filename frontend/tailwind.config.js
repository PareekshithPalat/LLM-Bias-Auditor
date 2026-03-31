/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#07111f",
        slate: "#dde5ef",
        signal: "#ff6b35",
        cyan: "#4ecdc4",
        sand: "#f7efe5"
      },
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        body: ["'Manrope'", "sans-serif"]
      },
      boxShadow: {
        panel: "0 24px 60px rgba(7, 17, 31, 0.12)"
      }
    }
  },
  plugins: []
};
