import { lazy, Suspense, useEffect, useRef, useState } from 'react'
import { AppBar, Box, Button, IconButton, Snackbar, Stack, Toolbar, Tooltip, Typography } from '@mui/material'
import ArrowForward from '@mui/icons-material/ArrowForward'
import DarkMode from '@mui/icons-material/DarkMode'
import LightMode from '@mui/icons-material/LightMode'
import RestartAlt from '@mui/icons-material/RestartAlt'

import ChatInput from './components/ChatInput'
import TypingIndicator from './components/TypingIndicator'
import productImage from './productImage'

// Load Markdown and the animated cards alongside the first search request.
const ChatWindow = lazy(() => import('./components/ChatWindow'))
const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000'
const SESSION_KEY = 'commerce-session-id'
const examples = [
  'Find black backpacks under $100',
  'Show me watches and compare the first two',
  'Running shoes in stock',
]

function getSessionId() {
  const saved = sessionStorage.getItem(SESSION_KEY)
  if (saved) return saved
  const id = Array.from(crypto.getRandomValues(new Uint8Array(16)), n => n.toString(16).padStart(2, '0')).join('')
  sessionStorage.setItem(SESSION_KEY, id)
  return id
}

export default function App({ mode, toggleMode }) {
  const [sessionId] = useState(getSessionId)
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [errorMsg, setErrorMsg] = useState('')
  const currentRequest = useRef(null)
  const acknowledgedTurn = useRef(0)
  const previews = useRef([])

  useEffect(() => {
    const urls = previews.current
    return () => {
      currentRequest.current?.abort()
      urls.forEach(url => URL.revokeObjectURL(url))
    }
  }, [])

  const post = async (endpoint, body, userContent) => {
    if (currentRequest.current) return
    const ctrl = new AbortController()
    currentRequest.current = ctrl
    setLoading(true)
    if (userContent) setMessages(m => [...m, { role: 'user', content: userContent }])
    try {
      const form = body instanceof FormData
      const headers = { 'X-Session-Id': sessionId }
      if (!form) headers['Content-Type'] = 'application/json'
      const res = await fetch(BACKEND_URL + endpoint, {
        method: 'POST', headers, body: form ? body : JSON.stringify(body), signal: ctrl.signal,
      })
      const data = await res.json()
      if (ctrl.signal.aborted) return
      if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Request failed.')
      if (endpoint === '/reset-memory') {
        acknowledgedTurn.current = 0
        previews.current.splice(0).forEach(url => URL.revokeObjectURL(url))
        setMessages([])
        setErrorMsg(data.response)
        return
      }
      if (typeof data.response !== 'string' || !Array.isArray(data.products)) {
        throw new Error('Unexpected backend response.')
      }
      // Keep each shortlist and its one-based references together.
      if (data.agent) acknowledgedTurn.current = data.agent.turn
      setMessages(m => [...m, { role: 'assistant', ...data, content: data.response }])
    } catch (e) {
      if (!ctrl.signal.aborted) setErrorMsg(e.name === 'Error' ? e.message : 'Failed to contact backend.')
    } finally {
      if (currentRequest.current === ctrl) {
        currentRequest.current = null
        setLoading(false)
      }
    }
  }

  const handleStop = () => {
    currentRequest.current?.abort()
    currentRequest.current = null
    setLoading(false)
  }

  const sendMessage = (text, file) => {
    if (!file) return post('/chat', { message: text, expected_turn: acknowledgedTurn.current }, text)
    const form = new FormData()
    form.append('message', text)
    form.append('file', file)
    const image = URL.createObjectURL(file)
    previews.current.push(image)
    return post('/chat-multimodal', form, { text, image })
  }

  const handleSearchSimilar = product => {
    const image = productImage(product.image_path)
    return post('/search-similar-product', { product_id: product.id }, {
      text: 'Find products visually similar to ' + product.name, image,
    })
  }

  return (
    <Box display="flex" flexDirection="column" height="100dvh">
      <AppBar position="static" color="default" elevation={1}>
        <Toolbar>
          <Box flexGrow={1} py={0.75}>
            <Typography variant="h6" lineHeight={1.3}>AI Commerce Assistant</Typography>
            <Typography component="div" variant="caption" color="text.secondary" lineHeight={1.3}>
              Simulated prices, ratings and stock
            </Typography>
          </Box>
          <Tooltip title="Clear conversation and preferences">
            <span>
              <IconButton
                aria-label="Clear conversation and preferences" color="inherit" disabled={loading}
                onClick={() => post('/reset-memory', {})}
              >
                <RestartAlt />
              </IconButton>
            </span>
          </Tooltip>
          <IconButton aria-label="Toggle theme" onClick={toggleMode} color="inherit">
            {mode === 'light' ? <DarkMode /> : <LightMode />}
          </IconButton>
        </Toolbar>
      </AppBar>
      <Box role="log" aria-label="Conversation" flex={1} overflow="auto" p={2} bgcolor="background.default">
        {!loading && messages.length === 0 ? (
          <Stack spacing={2} maxWidth={560} mx="auto" minHeight="100%" justifyContent="center" py={2}>
            <Typography variant="h4" fontWeight={650} letterSpacing="-0.03em">
              What are you looking for?
            </Typography>
            <Typography color="text.secondary">
              Describe an item or attach a photo. Then narrow the search, compare options or ask for something cheaper.
            </Typography>
            <Stack spacing={1}>
              {examples.map(text => (
                <Button key={text} variant="outlined" endIcon={<ArrowForward />} onClick={() => sendMessage(text)}
                  sx={{ justifyContent: 'space-between', textAlign: 'left', py: 1.5, borderRadius: 3,
                    borderColor: 'divider', bgcolor: 'background.paper', color: 'text.primary' }}>
                  {text}
                </Button>
              ))}
            </Stack>
          </Stack>
        ) : (
          <Suspense fallback={<TypingIndicator />}>
            <ChatWindow messages={messages} loading={loading}
              onSearchSimilar={handleSearchSimilar} onFollowUp={sendMessage} />
          </Suspense>
        )}
      </Box>
      <Box borderTop="1px solid" borderColor="divider" p={2} display="flex" justifyContent="center">
        <Box width="100%" maxWidth="800px">
          <ChatInput onSend={sendMessage} disabled={loading} isGenerating={loading} onStop={handleStop} />
        </Box>
      </Box>
      <Snackbar open={!!errorMsg} autoHideDuration={3000} message={errorMsg} onClose={() => setErrorMsg('')}
        anchorOrigin={{ vertical: 'top', horizontal: 'center' }} sx={{ pointerEvents: 'none' }} />
    </Box>
  )
}
