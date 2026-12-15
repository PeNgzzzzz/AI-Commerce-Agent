import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react-swc';

export default defineConfig({
  plugins: [react()],
  // Discover the lazy result panel before the first search to avoid a mid-chat reload.
  optimizeDeps: {
    entries: ['index.html', 'src/components/ChatWindow.jsx'],
    include: [
      '@mui/icons-material/ThumbUpOutlined', '@mui/icons-material/ThumbDownOutlined',
      '@mui/icons-material/Tune', '@mui/icons-material/Close',
      '@mui/icons-material/LockOutlined', '@mui/icons-material/LockOpenOutlined',
      '@mui/icons-material/SwapHorizRounded', '@mui/icons-material/TuneRounded',
    ],
  },
  server: {
    port: 3000,
  },
});
