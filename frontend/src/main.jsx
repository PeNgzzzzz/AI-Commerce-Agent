// main.jsx
import React, { useState } from 'react'
import ReactDOM from 'react-dom/client'
import { CssBaseline, ThemeProvider, createTheme } from '@mui/material'
import App from './App'
import './index.css'

export function Root() {
  const [mode, setMode] = useState('dark')
  const dark = mode === 'dark'
  const theme = createTheme({
    palette: {
      mode,
      primary: { main: dark ? '#83d9c1' : '#10624f' },
      background: { default: dark ? '#111718' : '#f6f8f7', paper: dark ? '#1b2324' : '#ffffff' },
    },
    typography: {
      fontFamily: '"Inter", "PingFang SC", "Microsoft YaHei", "Segoe UI", Arial, sans-serif',
      button: { textTransform: 'none' },
    },
  })

  const toggleMode = () => {
    setMode((prev) => (prev === 'light' ? 'dark' : 'light'))
  }

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      {/* Pass both mode and toggler into App */}
      <App mode={mode} toggleMode={toggleMode} />
    </ThemeProvider>
  )
}

ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <Root />
  </React.StrictMode>
)
