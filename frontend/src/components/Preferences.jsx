import { useState } from 'react'
import { Box, Button, Dialog, DialogContent, DialogTitle, Divider, IconButton,
  Stack, TextField, Typography } from '@mui/material'
import Close from '@mui/icons-material/Close'
import Tune from '@mui/icons-material/Tune'

function duration(seconds) {
  if (seconds % 86400 === 0) return seconds / 86400 + ' days'
  if (seconds % 60 === 0) return seconds / 60 + ' minutes'
  return seconds + ' seconds'
}

export default function Preferences({ status, retention, connected, disabled, onDevice, onCommand }) {
  const [open, setOpen] = useState(false)
  const [value, setValue] = useState('')
  const paused = status === 'paused'
  const gift = status === 'gift'
  const inactive = status === 'disabled'
  const label = { paused: 'Memory paused', gift: 'Gift mode', device: 'Browser memory',
    disabled: 'Memory off', session: 'This tab' }[status]
  function close() {
    setOpen(false)
    setValue('')
  }
  function run(message) {
    close()
    onCommand(message)
  }
  return (
    <>
      <Button onClick={() => setOpen(true)} disabled={disabled} aria-label="Preferences"
        color={connected || paused || gift ? 'primary' : 'inherit'}
        sx={{ minWidth: 40, gap: 0.75, px: 1, borderRadius: 3 }}>
        <Tune />
        <Box component="span" display={{ xs: 'none', sm: 'inline' }}>{label}</Box>
      </Button>
      <Dialog open={open} onClose={close} fullWidth maxWidth="xs" aria-labelledby="pref-title"
        slotProps={{ paper: { sx: { m: 2, width: 'calc(100% - 32px)', borderRadius: 4 } } }}>
        <DialogTitle id="pref-title" sx={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          Preferences
          <IconButton aria-label="Close preferences" onClick={close}><Close /></IconButton>
        </DialogTitle>
        <DialogContent>
          <Stack spacing={2}>
            <Box>
              <Typography variant="subtitle2" color="primary">{label}</Typography>
              <Typography variant="body2" color="text.secondary" mt={0.5}>
                {inactive ? 'Personalization is disabled on this server.'
                  : gift ? 'This search ignores your preferences and saves no feedback.'
                    : paused ? 'Preferences stay saved while personalization and learning are paused.'
                      : 'Your choices help sort similar items. Explicit search filters always take priority.'}
              </Typography>
              {retention && !inactive && (
                <Typography variant="caption" display="block" mt={0.75} color="text.secondary">
                  Up to {retention.event_limit} events. Profiles expire after {duration(connected
                    ? retention.device_ttl_seconds : retention.session_ttl_seconds)} without updates.
                </Typography>
              )}
            </Box>
            {!inactive && !gift && !paused && (
              <Box component="form" onSubmit={event => {
                event.preventDefault()
                if (value.trim()) run('Remember I prefer ' + value.trim())
              }}>
                <TextField label="Preferred color, brand or budget" fullWidth size="small"
                  value={value} onChange={e => setValue(e.target.value)}
                  placeholder="Red backpacks under $90" slotProps={{ htmlInput: { maxLength: 200 } }} />
                <Button type="submit" variant="contained" disableElevation fullWidth disabled={!value.trim()}
                  sx={{ mt: 1, borderRadius: 2 }}>Save preference</Button>
              </Box>
            )}
            {!inactive && (
              <Stack spacing={1}>
                {!gift && <Button variant="outlined" onClick={() => run('Show my preferences')}>Show my preferences</Button>}
                {!gift && <Button variant="outlined" onClick={() => run(paused ? 'Resume memory' : 'Pause memory')}>
                  {paused ? 'Resume memory' : 'Pause memory'}
                </Button>}
                {!paused && <Button variant="outlined" onClick={() => run(gift ? 'Shopping for myself' : 'Gift mode')}>
                  {gift ? 'Shopping for myself' : 'Gift mode'}
                </Button>}
              </Stack>
            )}
            <Divider />
            <Box>
              <Typography variant="subtitle2">Across visits</Typography>
              <Typography variant="body2" color="text.secondary" mt={0.5}>
                {connected
                  ? 'Anyone using this browser can see your preferences. Disconnecting clears them and starts a new chat.'
                  : 'Save preferences and recent item activity on the server for this browser. Starts a fresh chat. Use a private browser profile.'}
                {!connected && retention && ' Expires after ' + duration(retention.device_ttl_seconds) + ' without updates.'}
              </Typography>
              <Button fullWidth sx={{ mt: 1 }} color={connected ? 'error' : 'primary'}
                disabled={!connected && inactive} onClick={() => { close(); onDevice(!connected) }}>
                {connected ? 'Clear and disconnect' : 'Remember on this browser'}
              </Button>
              {!inactive && <Button fullWidth color="error" onClick={() => run('Forget my preferences')}>
                Clear preferences and chat
              </Button>}
            </Box>
          </Stack>
        </DialogContent>
      </Dialog>
    </>
  )
}
