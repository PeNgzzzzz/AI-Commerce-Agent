import { useState } from 'react'
import { Box, Button, Chip, Collapse, Divider, LinearProgress, Stack, TextField, Typography } from '@mui/material'
import Lock from '@mui/icons-material/LockOutlined'
import Unlock from '@mui/icons-material/LockOpenOutlined'
import Swap from '@mui/icons-material/SwapHorizRounded'
import Adjust from '@mui/icons-material/TuneRounded'
import productImage from '../productImage'

const money = value => '$' + value.toFixed(2)
const numeric = { fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap' }
const title = text => text.charAt(0).toUpperCase() + text.slice(1).replaceAll('_', ' ')

function BudgetEditor({ bundle, send, loading }) {
  const [editing, setEditing] = useState(bundle.status === 'needs_budget')
  const [value, setValue] = useState(bundle.budget ?? '')
  if (!editing) return (
    <Button size="small" disabled={loading} onClick={() => setEditing(true)} startIcon={<Adjust />}>
      Edit budget
    </Button>
  )
  return (
    <Box component="form" onSubmit={e => {
      e.preventDefault()
      send('Budget $' + Number(value).toFixed(2))
    }} display="flex" gap={1} alignItems="center" py={0.75}>
      <TextField size="small" type="number" label="Total cap ($)" name="budget"
        value={value} disabled={loading} required sx={{ width: 136 }}
        slotProps={{ htmlInput: { min: 0, max: 99999999.99, step: 0.01, inputMode: 'decimal' } }}
        onChange={e => setValue(e.target.value)} />
      <Button type="submit" disabled={loading || value === ''} size="small" variant="outlined">Apply</Button>
    </Box>
  )
}

export default function BundlePanel({ agent, products, loading, latest, onFollowUp }) {
  const bundle = agent.bundle
  const ready = bundle.status === 'ready'
  const { total, budget, remaining, shortfall, minimum, cheapest, slots } = bundle
  const [compare, setCompare] = useState(agent.steps.some(s => s.name === 'explain_tradeoff') && ready)
  const filters = [
    bundle.same_color && 'Same color', bundle.different_brands && 'Distinct brands',
    bundle.same_brand && 'Same brand', bundle.different_colors && 'Distinct colors',
    ...bundle.prefer_matching.map(x => 'Prefer same ' + x),
    ...bundle.prefer_distinct.map(x => 'Prefer different ' + x + 's'),
    ...bundle.excluded_brands.map(x => 'No ' + title(x)), ...bundle.excluded_colors.map(x => 'No ' + x),
    ...[...bundle.prefer_colors, ...bundle.prefer_brands].map(x => 'Prefer ' + x),
  ].filter(Boolean)
  const amount = ready ? total : minimum
  const unlock = bundle.unlock_option
  const unlockText = unlock && 'Unlock ' + unlock.positions.map(i => '#' + i).join(' and ')
  const canCompare = cheapest.length > 0
  const buttonProps = { disabled: loading, size: 'small' }
  const budgetLabel = budget == null ? 'Set a budget'
    : (bundle.strict ? 'under ' : ready ? 'of ' : 'budget ') + money(budget)
  return (
    <Stack component="section" aria-label="Shopping bundle" sx={{
      bgcolor: 'background.paper', border: 1, borderColor: 'divider', borderRadius: 3,
      px: { xs: 1.75, sm: 2.75 }, py: 2, gap: 1.25, minWidth: 0,
    }}>
      <Stack spacing={1}>
        <Stack direction="row" alignItems="center" justifyContent="space-between" flexWrap="wrap" gap={0.75}>
          <Typography fontWeight={650}>{ready ? 'Your bundle' : 'Review your bundle'} · {slots.length} items</Typography>
          {latest && <BudgetEditor bundle={bundle} send={onFollowUp} loading={loading} />}
        </Stack>
        <Stack direction="row" alignItems="baseline" gap={1} flexWrap="wrap">
          {amount != null && <Typography variant="h5" fontWeight={650} sx={numeric}>
            {money(amount)}
          </Typography>}
          <Typography variant="body2" color="text.secondary">
            {!ready && amount != null ? 'minimum · ' : ''}{budgetLabel}
          </Typography>
          {shortfall != null
            ? <Typography color="warning.main" fontWeight={600} variant="body2" sx={{ ...numeric, ml: 'auto' }}>
                {money(shortfall)} short
              </Typography>
            : ready && <Typography color="primary.main" fontWeight={600} variant="body2" sx={{ ...numeric, ml: 'auto' }}>
                {money(remaining)} left
              </Typography>}
        </Stack>
        {amount != null && budget != null && (
          <LinearProgress aria-label="Budget used" variant="determinate" color={ready ? 'primary' : 'warning'}
            value={budget > 0 ? Math.min(100, 100 * amount / budget) : 100} sx={{ height: 6, borderRadius: 4 }} />
        )}
        {filters.length > 0 && <Stack direction="row" gap={0.75} flexWrap="wrap">
          {filters.map(text => <Chip key={text} label={text} size="small" />)}
        </Stack>}
      </Stack>
      <Stack divider={<Divider />}>
        {slots.map((slot, i) => {
          const p = products[i]
          const num = '#' + slot.position
          const locked = slot.locked
          const name = [num, title(slot.article), ...slot.colors, ...slot.brands,
            slot.max_price != null && (slot.max_inclusive ? '≤ ' : '< ') + money(slot.max_price),
          ].filter(Boolean).join(' · ')
          const reasons = p?.match_debug?.preference_reasons ?? []
          return (
            <Stack key={slot.article} direction="row" py={1.25} spacing={{ xs: 1.25, sm: 2 }} alignItems="center">
              {p && <Box component="img" src={productImage(p.image_path)} alt={p.name}
                sx={{ width: { xs: 70, sm: 100 }, height: { xs: 80, sm: 96 }, objectFit: 'contain',
                  bgcolor: '#fff', borderRadius: 2, flexShrink: 0 }} />}
              <Stack flex={1} minWidth={0} spacing={0.4}>
                <Stack direction="row" alignItems="center" flexWrap="wrap" columnGap={1}>
                  <Typography variant="caption" color={slot.missing ? 'warning.main' : 'text.secondary'}>
                    {name}{slot.missing && ' · No match'}
                  </Typography>
                  {bundle.changed.includes(slot.position) && <Typography variant="caption" color="primary.main">Replaced</Typography>}
                  {locked && <Typography color="primary.main" variant="caption" fontWeight={600}>Locked</Typography>}
                </Stack>
                {p && <Stack direction="row" gap={0.5} justifyContent="space-between" flexWrap="wrap">
                  <Typography variant="body2" fontWeight={600} sx={{ overflowWrap: 'anywhere' }}>{p.name}</Typography>
                  <Typography variant="body2" fontWeight={600} sx={numeric}>{money(p.price)}</Typography>
                </Stack>}
                {reasons.length > 0 && <Typography variant="caption" color="text.secondary">{reasons.join(' · ')}</Typography>}
                {latest && <Stack direction="row" gap={0.75} flexWrap="wrap">
                  {(ready || locked) && <Button {...buttonProps} startIcon={locked ? <Unlock /> : <Lock />}
                    onClick={() => onFollowUp((locked ? 'Unlock ' : 'Lock ') + num)}>
                    {locked ? 'Unlock' : 'Lock'} {num}
                  </Button>}
                  {ready && !locked && <Button {...buttonProps} startIcon={<Swap />}
                    onClick={() => onFollowUp('Replace ' + num)}>Replace {num}</Button>}
                  {slot.missing && slot.colors.length > 0 && <Button {...buttonProps}
                    onClick={() => onFollowUp(num + ' any color')}>Any color {num}</Button>}
                  {slot.missing && slot.brands.length > 0 && <Button {...buttonProps}
                    onClick={() => onFollowUp(num + ' any brand')}>Any brand {num}</Button>}
                </Stack>}
              </Stack>
            </Stack>
          )
        })}
      </Stack>
      {canCompare && <Collapse in={compare}>
        <Stack spacing={1} role="group" aria-label="Lowest price bundle" bgcolor="action.hover" borderRadius={2} p={1.5}>
          <Typography fontWeight={600} variant="body2">Lowest price · {money(minimum)}</Typography>
          {cheapest.map((p, i) => (
            <Stack key={p.id} direction="row" alignItems="center" spacing={1}>
              <Box component="img" src={productImage(p.image_path)} alt="" width={42} height={42}
                sx={{ objectFit: 'contain', bgcolor: '#fff', borderRadius: 1 }} />
              <Typography variant="body2" flex={1}>{p.id === products[i].id ? 'Keep #' + (i + 1) : p.name}</Typography>
              <Typography variant="body2" sx={numeric}>{money(p.price)}</Typography>
            </Stack>
          ))}
          {latest && <Button {...buttonProps} onClick={() => onFollowUp('Use cheapest bundle')}
            variant="contained" disableElevation>Use cheapest bundle</Button>}
        </Stack>
      </Collapse>}
      {latest && <Stack direction="row" gap={1} alignItems="center" flexWrap="wrap">
        {unlock && <Button {...buttonProps} variant="outlined" onClick={() => onFollowUp(unlockText)}>
          {unlockText} · from {money(unlock.minimum)}
        </Button>}
        {canCompare && <Button {...buttonProps} variant="outlined" aria-expanded={compare} onClick={() => setCompare(!compare)}>
          {compare ? 'Hide comparison' : total > minimum ? 'Compare · save ' + money(total - minimum) : 'Compare alternative'}
        </Button>}
        {ready && <Button {...buttonProps} onClick={() => onFollowUp('Show recommended bundle')}>Re-optimize all</Button>}
        {!ready && minimum != null && <Button {...buttonProps} variant="outlined"
          onClick={() => onFollowUp('Budget $' + minimum.toFixed(2))}>Set budget to {money(minimum)}</Button>}
        {bundle.can_undo && <Button {...buttonProps} onClick={() => onFollowUp('Undo')}>Undo edit</Button>}
        <Button {...buttonProps} color="inherit" onClick={() => onFollowUp('Start over')}>Start over</Button>
      </Stack>}
    </Stack>
  )
}
