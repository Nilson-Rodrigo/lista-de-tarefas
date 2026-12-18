import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { VitePWA } from "vite-plugin-pwa";

const base = process.env.VITE_BASE_PATH || "/";
export default defineConfig({
  base,
  plugins: [
    react(),
    VitePWA({
      registerType: "autoUpdate",
      includeAssets: ["icon-192.png", "icon-512.png", "apple-touch-icon.png"],
      manifest: {
        name: "feito. | Estação de Tarefas",
        short_name: "feito.",
        description: "Organize suas missões com Jivas.",
        lang: "pt-BR",
        start_url: "./",
        scope: "./",
        display: "standalone",
        theme_color: "#0c1024",
        background_color: "#090c1c",
        icons: [
          { src: "icon-192.png", sizes: "192x192", type: "image/png", purpose: "any" },
          { src: "icon-512.png", sizes: "512x512", type: "image/png", purpose: "any" },
          { src: "icon-maskable.png", sizes: "512x512", type: "image/png", purpose: "maskable" },
        ],
      },
      workbox: {
        globPatterns: ["**/*.{js,css,html,png,webp,ico,svg,woff2}"],
        navigateFallback: "index.html",
        // No deploy integrado, a PWA não deve tomar o lugar da API ou do Swagger.
        navigateFallbackDenylist: [/^\/(docs|redoc|tarefas|healthz)(?:\/|$)/, /^\/openapi\.json$/, /^\/\.well-known\//],
        cleanupOutdatedCaches: true,
        maximumFileSizeToCacheInBytes: 4 * 1024 * 1024,
      },
      devOptions: { enabled: false },
    }),
  ],
  server: { port: 5173 }
});
