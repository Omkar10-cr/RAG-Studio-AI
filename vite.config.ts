import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import { fileURLToPath, URL } from "node:url";
export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: { alias: { "@": fileURLToPath(new URL(".", import.meta.url)) } },
  publicDir: false,
  base: "/assets/",
  build: {
    outDir: "public/assets", emptyOutDir: false,
    lib: { entry: "frontend/enhancements.tsx", name: "RagStudioUI", formats: ["es"], fileName: () => "enhancements.js", cssFileName: "enhancements" },
    assetsInlineLimit: 0, sourcemap: false,
    rollupOptions: { output: { assetFileNames: "[name]-[hash][extname]" } },
  },
});
