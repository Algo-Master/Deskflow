import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// Lock the dev server to port 8080 so the backend's CORS allow-list
// (http://localhost:8080) matches. The strict flag fails fast instead of
// silently hopping to 8081 if the port is taken.
export default defineConfig({
  plugins: [react()],
  server: {
    port: 8080,
    strictPort: true,
  },
});
