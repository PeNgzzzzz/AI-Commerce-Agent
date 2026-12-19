import { Box, Button, Card, IconButton, Stack, Tooltip, Typography } from '@mui/material'
import ImageSearchIcon from '@mui/icons-material/ImageSearch'
import ThumbUpOutlinedIcon from '@mui/icons-material/ThumbUpOutlined'
import ThumbDownOutlinedIcon from '@mui/icons-material/ThumbDownOutlined'
import { motion as Motion } from 'framer-motion'

import productImage from '../productImage'

export default function ProductCard({ product, position, onSearchSimilar, onFeedback, disabled, personalized, selectedFor }) {
  const { name, description, price, rating, image_path, inventory_status, category, color, material,
    tags = [], use_cases = [], features = [] } = product
  const src = productImage(image_path)
  const reasons = personalized && product.match_debug?.preference_reasons
  const details = [
    ['Category', category], ['Material', material], ['Use cases', use_cases.slice(0, 3).join(', ')],
    ['Features', features.slice(0, 3).join(', ')], ['Tags', tags.slice(0, 5).join(', ')],
  ]

  return (
    <Motion.div initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.18 }}>
      <Card variant="outlined" component="article" aria-label={`Option ${position}, ${name}`}
        sx={{ p: 1.5, borderRadius: 3, overflowWrap: 'anywhere', borderColor: selectedFor ? 'primary.main' : undefined }}>
        <Box sx={{ display: 'flex', flexDirection: { xs: 'row', sm: 'column' }, gap: 1.5 }}>
          <Box sx={{ position: 'relative', flexShrink: 0, width: { xs: 96, sm: '100%' }, height: { xs: 112, sm: 154 },
            borderRadius: 2, overflow: 'hidden', bgcolor: '#fff' }}>
            <img src={src} alt={name} style={{ width: '100%', height: '100%', display: 'block', objectFit: 'contain' }} />
            <Box component="span" sx={{ position: 'absolute', left: 6, top: 6, bgcolor: '#162929', color: '#fff',
              fontWeight: 700, fontSize: 13, borderRadius: 1, px: 0.75, py: 0.25 }}>
              #{position}
            </Box>
          </Box>
          <Stack spacing={0.5} flex={1} minWidth={0}>
            {selectedFor && (
              <Typography variant="caption" color="primary" fontWeight={700}>
                Selected for {selectedFor}
              </Typography>
            )}
            <Typography variant="subtitle2" fontWeight={650} lineHeight={1.35} minHeight={{ sm: '2.7em' }}>
              {name}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              {color} · {inventory_status?.replaceAll('_', ' ')}
            </Typography>
            <Stack direction="row" gap={1} justifyContent="space-between" alignItems="center" flexWrap="wrap">
              <Typography variant="subtitle1" fontWeight={700}>${price?.toFixed(2) ?? '--'}</Typography>
              {rating != null && (
                <Typography variant="caption" color="text.secondary" aria-label={`Rating ${rating} out of 5`}>
                  ★ {rating.toFixed(1)}
                </Typography>
              )}
            </Stack>
          </Stack>
        </Box>
        {reasons?.length > 0 && (
          <Typography variant="caption" color="primary" display="block" mt={1}>
            {reasons.join(' · ')}
          </Typography>
        )}
        <Box component="details" sx={{ mt: 1, mb: 1.5, fontSize: 13, color: 'text.secondary',
          '& summary': { cursor: 'pointer', color: 'text.primary' } }}>
          <summary>More details</summary>
          <Typography fontSize="inherit" my={1}>{description}</Typography>
          {details.map(([label, value]) => value && (
            <div key={label}><b>{label}</b> {value}</div>
          ))}
          {personalized && onFeedback && (
            <Stack direction="row" gap={0.5} mt={1} flexWrap="wrap">
              <Button size="small" disabled={disabled} onClick={() => onFeedback('Select #' + position)}>
                Select #{position}
              </Button>
              <Button size="small" disabled={disabled} onClick={() => onFeedback('Why #' + position)}>
                Why #{position}?
              </Button>
              <Button size="small" color="inherit" disabled={disabled} onClick={() => onFeedback('Dislike #' + position)}
                aria-label={'Show fewer like option ' + position}>Less like this</Button>
            </Stack>
          )}
        </Box>
        <Stack direction="row" spacing={0.5} alignItems="center">
          <Button fullWidth size="small" variant="outlined" disabled={disabled}
            startIcon={<ImageSearchIcon fontSize="small" />} onClick={() => onSearchSimilar(product)}>
            Search Similar
          </Button>
          {onFeedback && <>
            <Tooltip title="I like this style. Use it as the new photo reference.">
              <IconButton aria-label={`Use option ${position} as my preferred style`} disabled={disabled}
                onClick={() => onFeedback(`I like #${position}`)}>
                <ThumbUpOutlinedIcon fontSize="small" />
              </IconButton>
            </Tooltip>
            <Tooltip title="Hide this item for this search">
              <IconButton aria-label={`Hide option ${position}`} disabled={disabled}
                onClick={() => onFeedback(`Hide #${position}`)}>
                <ThumbDownOutlinedIcon fontSize="small" />
              </IconButton>
            </Tooltip>
          </>}
        </Stack>
      </Card>
    </Motion.div>
  )
}
