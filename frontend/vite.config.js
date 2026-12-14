import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react-swc';

export default defineConfig({
  plugins: [react()],
  // Discover the lazy result panel before the first search to avoid a mid-chat reload.
  optimizeDeps: {
    entries: ['index.html', 'src/components/ChatWindow.jsx'],
  },
  server: {
    port: 3000,
  },
});
