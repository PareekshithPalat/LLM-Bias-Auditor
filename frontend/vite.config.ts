import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (id.includes("node_modules")) {
            if (id.includes("recharts")) {
              return "vendor-recharts";
            }
            if (id.includes("react-dom")) {
              return "vendor-react-dom";
            }
            if (id.match(/[\\/]react([\\/]|$)/)) {
              return "vendor-react";
            }
            if (id.includes("axios")) {
              return "vendor-axios";
            }
          }
        }
      }
    }
  },
  server: {
    host: "0.0.0.0",
    port: 5173
  }
});
