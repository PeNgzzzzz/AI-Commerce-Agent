import { lazy, Suspense, useCallback, useEffect, useRef, useState } from 'react'
import { AppBar, Box, Button, IconButton, Snackbar, Stack, Toolbar, Tooltip, Typography } from '@mui/material'
import ArrowForward from '@mui/icons-material/ArrowForward'
import DarkMode from '@mui/icons-material/DarkMode'
import LightMode from '@mui/icons-material/LightMode'
import RestartAlt from '@mui/icons-material/RestartAlt'

import ChatInput from './components/ChatInput'
import Preferences from './components/Preferences'
import TypingIndicator from './components/TypingIndicator'
import productImage from './productImage'

// Load Markdown and the animated cards alongside the first search request.
const ChatWindow = lazy(() => import('./components/ChatWindow'))
const BACKEND_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000'
const SESSION_KEY = 'commerce-session-id'
const DEVICE_KEY = 'commerce-memory-key'
const examples = [
  'A backpack, running shoes and a cap for $300 total',
  'Find black backpacks under $100',
  'Show me watches and compare the first two',
  'Running shoes in stock',
]

function randomKey(bytes) {
  return Array.from(crypto.getRandomValues(new Uint8Array(bytes)), n => n.toString(16).padStart(2, '0')).join('')
}

function newSession() {
  const id = randomKey(16)
  try { sessionStorage.setItem(SESSION_KEY, id) } catch { /* Use this page only. */ }
  return id
}

function getSessionId() {
  try { return sessionStorage.getItem(SESSION_KEY) || newSession() } catch { return newSession() }
}

function getDeviceKey() {
  try {
    const key = localStorage.getItem(DEVICE_KEY)
    return /^[a-f0-9]{64}$/.test(key) ? key : ''
  } catch { return '' }
}

function sessionHeaders(sessionId, deviceKey) {
  return { 'X-Session-Id': sessionId, ...(deviceKey ? { 'X-Memory-Key': deviceKey } : {}) }
}

export default function App({ mode, toggleMode }) {
  const [sessionId, setSessionId] = useState(getSessionId)
  const [deviceKey, setDeviceKey] = useState(getDeviceKey)
  const [retention, setRetention] = useState(null)
  const [memory, setMemory] = useState(deviceKey ? 'device' : 'session')
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [errorMsg, setErrorMsg] = useState('')
  const currentRequest = useRef(null)
  const acknowledgedTurn = useRef(0)
  const preferenceTurn = useRef(0)
  const previews = useRef([])
  const channel = useRef(null)

  const clearPage = useCallback(() => {
    acknowledgedTurn.current = 0
    preferenceTurn.current = 0
    previews.current.splice(0).forEach(url => URL.revokeObjectURL(url))
    setMessages([])
  }, [])

  const changeIdentity = useCallback(key => {
    currentRequest.current?.abort()
    currentRequest.current = null
    setLoading(false)
    clearPage()
    setDeviceKey(key)
    setSessionId(newSession())
    setMemory(key ? 'device' : 'session')
  }, [clearPage])

  useEffect(() => {
    const ctrl = new AbortController()
    fetch(BACKEND_URL + '/memory-status', {
      headers: sessionHeaders(sessionId, deviceKey), signal: ctrl.signal,
    }).then(res => res.ok ? res.json() : null).then(data => {
      if (!data || ctrl.signal.aborted) return
      setRetention(data)
      if (!currentRequest.current && !acknowledgedTurn.current) {
        setMemory(data.memory)
        preferenceTurn.current = data.turn
      }
    }).catch(() => { /* A shopping response also provides the current mode. */ })
    return () => ctrl.abort()
  }, [sessionId, deviceKey])

  useEffect(() => {
    const syncKey = event => {
      if (deviceKey && (event.key === DEVICE_KEY || event.key === null)) changeIdentity(getDeviceKey())
    }
    window.addEventListener('storage', syncKey)
    if (deviceKey && typeof BroadcastChannel !== 'undefined') {
      const bus = new BroadcastChannel('commerce-memory')
      channel.current = bus
      bus.onmessage = event => {
        if (event.data === 'cleared') changeIdentity(getDeviceKey())
      }
    }
    return () => {
      window.removeEventListener('storage', syncKey)
      channel.current?.close()
      channel.current = null
    }
  }, [deviceKey, changeIdentity])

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
      const headers = sessionHeaders(sessionId, deviceKey)
      if (!form) headers['Content-Type'] = 'application/json'
      const res = await fetch(BACKEND_URL + endpoint, {
        method: 'POST', headers, body: form ? body : JSON.stringify(body), signal: ctrl.signal,
      })
      const data = await res.json()
      if (ctrl.signal.aborted) return
      if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Request failed.')
      if (endpoint === '/reset-memory') {
        clearPage()
        channel.current?.postMessage('cleared')
        setMemory(deviceKey ? 'device' : 'session')
        setErrorMsg(data.response)
        return true
      }
      if (typeof data.response !== 'string' || !Array.isArray(data.products)) {
        throw new Error('Unexpected backend response.')
      }
      // Keep each shortlist and its one-based references together.
      if (data.agent?.steps.some(step => step.name === 'forget_preferences')) {
        clearPage()
        channel.current?.postMessage('cleared')
      }
      if (data.agent) {
        acknowledgedTurn.current = data.agent.turn
        preferenceTurn.current = data.agent.turn
        setMemory(data.agent.memory)
      }
      setMessages(m => [...m, { role: 'assistant', ...data, content: data.response }])
      return true
    } catch (e) {
      if (!ctrl.signal.aborted) setErrorMsg(e.name === 'Error' ? e.message : 'Failed to contact backend.')
    } finally {
      if (currentRequest.current === ctrl) {
        currentRequest.current = null
        setLoading(false)
      }
    }
  }

  const toggleDevice = async connect => {
    if (!connect && !(await post('/reset-memory', {}))) return
    try {
      const key = connect ? getDeviceKey() || randomKey(32) : ''
      if (key) localStorage.setItem(DEVICE_KEY, key)
      else localStorage.removeItem(DEVICE_KEY)
      changeIdentity(key)
      setErrorMsg(connect ? 'This browser will remember your preferences.' : 'Browser memory disconnected.')
    } catch {
      setErrorMsg('Browser storage is unavailable. The setting could not be changed.')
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
    form.append('expected_turn', acknowledgedTurn.current)
    const image = URL.createObjectURL(file)
    previews.current.push(image)
    return post('/chat-multimodal', form, { text, image })
  }

  // Status can restore a settings command after a reload. Item ordinals
  // still require a shortlist acknowledged in this page.
  const sendPreference = text => post('/chat', { message: text, expected_turn: preferenceTurn.current }, text)

  const handleSearchSimilar = product => {
    const image = productImage(product.image_path)
    return post('/search-similar-product', { product_id: product.id, expected_turn: acknowledgedTurn.current }, {
      text: 'Find products visually similar to ' + product.name, image,
    })
  }

  return (
    <Box display="flex" flexDirection="column" height="100dvh">
      <AppBar position="static" color="default" elevation={1}>
        <Toolbar>
          <Box flexGrow={1} py={0.75}>
            <Typography variant="h6" fontSize={{ xs: 16, sm: 20 }} lineHeight={1.3}>AI Commerce Assistant</Typography>
            <Typography component="div" variant="caption" color="text.secondary" lineHeight={1.3}>
              {memory === 'gift' ? 'Gift mode · Memory off' : memory === 'paused' ? 'Memory paused'
                : 'Simulated prices, ratings and stock'}
            </Typography>
          </Box>
          <Preferences key={sessionId} status={memory} retention={retention} connected={!!deviceKey}
            disabled={loading} onDevice={toggleDevice} onCommand={sendPreference} />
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
              Describe an item, upload a photo or plan a bundle with a shared budget.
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
          <ChatInput key={sessionId} onSend={sendMessage} disabled={loading} isGenerating={loading} onStop={handleStop} />
        </Box>
      </Box>
      <Snackbar open={!!errorMsg} autoHideDuration={3000} message={errorMsg} onClose={() => setErrorMsg('')}
        anchorOrigin={{ vertical: 'top', horizontal: 'center' }} sx={{ pointerEvents: 'none' }} />
    </Box>
  )
}
